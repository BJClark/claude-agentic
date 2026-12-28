#!/usr/bin/env python3
"""Evaluate skill triggering accuracy across all skills in a skills directory.

Modes:
  offline  Stdlib BM25 + phrase + negative-trigger router (deterministic, zero API cost)
  claude   Optional live router via `claude -p` (requires Claude CLI outside sandbox)
  openai   Optional live router via OpenAI Chat Completions API (requires OPENAI_API_KEY)

Also supports exporting skill-creator compatible trigger sets:
  python3 scripts/evals/run_trigger_evals.py --export-skill-creator create-plan
"""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import os
import re
import subprocess
import sys
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frontmatter import ParsedSkill, load_skills

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "can", "could",
    "do", "does", "for", "from", "have", "has", "how", "i", "if", "in", "into",
    "is", "it", "its", "just", "me", "my", "need", "needs", "no", "not", "of",
    "on", "or", "our", "out", "please", "should", "so", "some", "that", "the",
    "their", "them", "then", "there", "these", "this", "to", "too", "up", "us",
    "use", "using", "want", "wants", "we", "what", "when", "where", "which",
    "who", "will", "with", "would", "you", "your", "only", "also", "about",
    "like", "let", "lets", "make", "get", "got", "go", "going", "now", "here",
    "they", "been", "being", "than", "after", "before", "over", "under", "very",
    "well", "right", "new", "one", "two", "three", "all", "any", "each", "more",
    "most", "other", "such", "may", "might", "must", "shall", "don", "doesn",
    "isn", "aren", "was", "were", "did", "done", "yet", "still", "always",
    "never", "without", "within", "via", "etc",
}


def stem(token: str) -> str:
    """Lightweight suffix stripper for deterministic offline matching."""
    t = token.lower()
    if len(t) <= 3:
        return t
    for suffix in ("ization", "ation", "ising", "izing", "ments", "ment", "ness", "able", "ible", "ings", "ing", "ers", "ies", "ied", "ed", "es", "s"):
        if t.endswith(suffix) and len(t) - len(suffix) >= 3:
            if suffix in ("ies", "ied"):
                return t[: -len(suffix)] + "y"
            return t[: -len(suffix)]
    return t


def tokenize(text: str) -> list[str]:
    raw = re.findall(r"[a-zA-Z0-9]+(?:-[a-zA-Z0-9]+)*", text.lower())
    out: list[str] = []
    for tok in raw:
        if tok in STOPWORDS:
            continue
        if "-" in tok:
            parts = [p for p in tok.split("-") if p and p not in STOPWORDS]
            out.extend(stem(p) for p in parts)
            out.append(tok)
        else:
            out.append(stem(tok))
    return out


def split_description(desc: str) -> tuple[str, str, list[str]]:
    """Split description into (positive_text, negative_text, quoted_phrases)."""
    neg_split = re.split(r"\bdo not use(?: for| on| when)?\b", desc, maxsplit=1, flags=re.IGNORECASE)
    pos_text = neg_split[0]
    neg_text = neg_split[1] if len(neg_split) > 1 else ""
    phrases = [p.strip().lower() for p in re.findall(r"'([^']{3,60})'", pos_text)]
    return pos_text, neg_text, phrases


def is_manual_only(skill: ParsedSkill) -> bool:
    if skill.frontmatter.get("disable-model-invocation") == "true":
        return True
    meta = skill.frontmatter.get("metadata")
    if isinstance(meta, dict) and meta.get("invocation") == "manual":
        return True
    return False


class OfflineRouter:
    """BM25 + quoted-phrase boost + negative-trigger penalty router over frontmatter."""

    def __init__(self, skills: list[ParsedSkill], threshold: float = 1.6):
        self.skills = skills
        self.threshold = threshold
        self.docs: dict[str, dict[str, Any]] = {}
        df: Counter[str] = Counter()

        for s in skills:
            desc = s.frontmatter.get("description", "")
            if not isinstance(desc, str):
                desc = ""
            pos_text, neg_text, phrases = split_description(desc)
            name_toks = tokenize(s.folder) * 2
            pos_toks = tokenize(pos_text)
            # Extract trigger section specifically for a mild boost
            trig_match = re.search(r"use when(.+)$", pos_text, flags=re.IGNORECASE)
            trig_toks = tokenize(trig_match.group(1)) if trig_match else []
            doc_toks = name_toks + pos_toks + trig_toks

            # Negative triggers: capture both exact named adjacent skills and phrases/tokens
            neg_clauses = [c.strip() for c in re.split(r"[.;,]|(?:\bor\b)", neg_text) if c.strip()]
            neg_skills = set(re.findall(r"\b([a-z0-9]+(?:-[a-z0-9]+)+)\b", neg_text.lower()))
            neg_toks = set(tokenize(neg_text))

            tf = Counter(doc_toks)
            for t in tf:
                df[t] += 1

            self.docs[s.folder] = {
                "tf": tf,
                "dl": len(doc_toks),
                "phrases": phrases,
                "neg_toks": neg_toks,
                "neg_clauses": neg_clauses,
                "neg_skills": neg_skills,
                "manual": is_manual_only(s),
            }

        self.n_docs = max(len(skills), 1)
        self.avgdl = sum(d["dl"] for d in self.docs.values()) / self.n_docs
        self.idf = {
            t: math.log((self.n_docs - freq + 0.5) / (freq + 0.5) + 1.0)
            for t, freq in df.items()
        }

    def rank(self, query: str) -> tuple[str | None, list[tuple[str, float]]]:
        q_lower = query.lower()
        q_toks = tokenize(query)
        q_tok_set = set(q_toks)
        k1, b = 1.4, 0.72
        scores: list[tuple[str, float]] = []

        for name, d in self.docs.items():
            # Manual-only skills should only auto-trigger if explicitly named or asked strongly
            explicit_name = bool(re.search(rf"(?:^|\s|/){re.escape(name)}(?:\s|$|[.,?!])", q_lower))
            score = 0.0
            for t in q_tok_set:
                tf = d["tf"].get(t, 0)
                if tf > 0:
                    idf = self.idf.get(t, 0.0)
                    denom = tf + k1 * (1.0 - b + b * d["dl"] / max(self.avgdl, 1.0))
                    score += idf * (tf * (k1 + 1.0)) / denom

            # Phrase matching against quoted trigger examples in description
            for ph in d["phrases"]:
                if ph in q_lower:
                    score += 3.5
                else:
                    ph_toks = set(tokenize(ph))
                    if len(ph_toks) >= 2:
                        overlap = len(ph_toks & q_tok_set) / len(ph_toks)
                        if overlap >= 0.75:
                            score += 1.6 * overlap

            # Exact skill name mention bonus (rare in evals, helpful for /skill style queries)
            if explicit_name:
                score += 6.0

            # Negative trigger penalty when query matches "Do not use for ..." tokens
            if d["neg_toks"] and not explicit_name:
                neg_hits = d["neg_toks"] & q_tok_set
                # Exclude tokens that are also core positive tokens of this skill
                pure_neg_hits = {t for t in neg_hits if d["tf"].get(t, 0) == 0}
                if pure_neg_hits:
                    penalty = sum(self.idf.get(t, 0.5) * 0.65 for t in pure_neg_hits)
                    score -= min(penalty, 4.5)

            # Extra restraint for manual-only skills unless explicitly invoked
            if d["manual"] and not explicit_name:
                score *= 0.62

            scores.append((name, round(score, 4)))

        scores.sort(key=lambda x: -x[1])
        top_name, top_score = scores[0] if scores else (None, 0.0)
        predicted = top_name if top_score >= self.threshold else None
        return predicted, scores[:5]


def _build_router_prompt(skills: list[ParsedSkill], query: str) -> str:
    catalog = []
    for s in skills:
        desc = s.frontmatter.get("description", "")
        manual = " [MANUAL-ONLY]" if is_manual_only(s) else ""
        catalog.append(f"- {s.folder}{manual}: {desc}")
    return (
        "You are a skill router. Choose the single best skill for the user query, "
        "or respond with NONE if no skill applies or if the query matches a MANUAL-ONLY "
        "skill without explicitly asking to invoke it.\n"
        "Respond with ONLY the exact skill name (or NONE).\n\n"
        "Skills:\n" + "\n".join(catalog) + f"\n\nUser query: {query}\nBest skill:"
    )


def route_claude(skills: list[ParsedSkill], query: str, model: str = "sonnet") -> tuple[str | None, list[tuple[str, float]]]:
    prompt = _build_router_prompt(skills, query)
    proc = subprocess.run(
        [
            "claude",
            "-p",
            "--model",
            model,
            "--settings",
            json.dumps({"disableAllHooks": True}),
            prompt,
        ],
        capture_output=True,
        text=True,
        timeout=90,
    )
    ans = proc.stdout.strip().splitlines()[-1].strip().strip("`") if proc.stdout.strip() else "NONE"
    valid = {s.folder for s in skills}
    pred = ans if ans in valid else None
    return pred, ([(pred, 1.0)] if pred else [])


def route_openai(skills: list[ParsedSkill], query: str, model: str = "gpt-4o-mini") -> tuple[str | None, list[tuple[str, float]]]:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is required for --mode openai")
    payload = json.dumps({
        "model": model,
        "temperature": 0,
        "messages": [{"role": "user", "content": _build_router_prompt(skills, query)}],
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=payload,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    ans = data["choices"][0]["message"]["content"].strip().strip("`")
    valid = {s.folder for s in skills}
    pred = ans if ans in valid else None
    return pred, ([(pred, 1.0)] if pred else [])


def export_skill_creator(triggers: list[dict[str, Any]], skill_name: str) -> list[dict[str, Any]]:
    positives = [
        {"query": t["query"], "should_trigger": True}
        for t in triggers
        if t["expected_skill"] == skill_name
    ]
    negatives = [
        {"query": t["query"], "should_trigger": False}
        for t in triggers
        if t["expected_skill"] != skill_name and (
            skill_name in t.get("confusable_with", []) or t["expected_skill"] is None
        )
    ]
    # Pad with additional negatives if needed to reach ~8-10 near-misses
    seen = {x["query"] for x in positives + negatives}
    for t in triggers:
        if len(negatives) >= 10:
            break
        if t["expected_skill"] != skill_name and t["query"] not in seen:
            negatives.append({"query": t["query"], "should_trigger": False})
            seen.add(t["query"])
    return positives + negatives


def compute_metrics(cases: list[dict[str, Any]], predictions: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(cases)
    top1_correct = 0
    top3_correct = 0
    near_total = 0
    near_correct = 0
    neg_total = 0
    neg_correct = 0

    tp: Counter[str] = Counter()
    fp: Counter[str] = Counter()
    fn: Counter[str] = Counter()
    confusions: Counter[tuple[str, str]] = Counter()

    for case, pred in zip(cases, predictions):
        exp = case["expected_skill"]
        got = pred["predicted"]
        top3 = [n for n, _ in pred["top5"][:3]]

        if got == exp:
            top1_correct += 1
        else:
            confusions[(str(exp), str(got))] += 1

        if exp is None:
            neg_total += 1
            if got is None:
                neg_correct += 1
                top3_correct += 1
        else:
            if exp in top3:
                top3_correct += 1
            if got == exp:
                tp[exp] += 1
            else:
                fn[exp] += 1
                if got is not None:
                    fp[got] += 1

        if case.get("category") == "near-miss":
            near_total += 1
            if got == exp:
                near_correct += 1

    all_skills = sorted({c["expected_skill"] for c in cases if c["expected_skill"] is not None})
    per_skill: dict[str, dict[str, float]] = {}
    f1s: list[float] = []
    for sk in all_skills:
        p = tp[sk] / (tp[sk] + fp[sk]) if (tp[sk] + fp[sk]) else 0.0
        r = tp[sk] / (tp[sk] + fn[sk]) if (tp[sk] + fn[sk]) else 0.0
        f1 = (2 * p * r / (p + r)) if (p + r) else 0.0
        per_skill[sk] = {"precision": round(p, 3), "recall": round(r, 3), "f1": round(f1, 3), "tp": tp[sk], "fp": fp[sk], "fn": fn[sk]}
        f1s.append(f1)

    return {
        "total_queries": total,
        "top1_accuracy": round(top1_correct / total, 4) if total else 0.0,
        "top3_recall": round(top3_correct / total, 4) if total else 0.0,
        "macro_f1": round(sum(f1s) / len(f1s), 4) if f1s else 0.0,
        "near_miss_accuracy": round(near_correct / near_total, 4) if near_total else 0.0,
        "near_miss_total": near_total,
        "negative_accuracy": round(neg_correct / neg_total, 4) if neg_total else 0.0,
        "negative_total": neg_total,
        "top_confusions": [
            {"expected": e, "predicted": p, "count": c}
            for (e, p), c in confusions.most_common(15)
        ],
        "per_skill": per_skill,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Run trigger evaluations against skills/*/SKILL.md")
    parser.add_argument("--skills-dir", default="skills", help="Directory containing skill folders")
    parser.add_argument("--triggers", default="evals/triggers.json", help="Path to triggers JSON dataset")
    parser.add_argument("--mode", choices=["offline", "claude", "openai"], default="offline")
    parser.add_argument("--model", default=None, help="Optional model override for claude/openai modes")
    parser.add_argument("--category", default=None, help="Comma-separated filter: positive,near-miss,negative")
    parser.add_argument("--workers", type=int, default=1, help="Concurrent worker threads for live modes")
    parser.add_argument("--min-top1", type=float, default=None, help="Exit 1 if Top-1 accuracy is below threshold (0-1)")
    parser.add_argument("--min-macro-f1", type=float, default=None, help="Exit 1 if Macro F1 is below threshold (0-1)")
    parser.add_argument("--threshold", type=float, default=1.6, help="Offline minimum trigger score")
    parser.add_argument("--json", help="Write full JSON results to path")
    parser.add_argument("--show-misses", action="store_true", help="Print every misrouted query")
    parser.add_argument("--export-skill-creator", help="Export skill-creator trigger JSON for one skill")
    args = parser.parse_args()

    triggers = json.loads(Path(args.triggers).read_text(encoding="utf-8"))

    if args.export_skill_creator:
        exported = export_skill_creator(triggers, args.export_skill_creator)
        print(json.dumps(exported, indent=2))
        return 0

    if args.category:
        allowed = {c.strip() for c in args.category.split(",") if c.strip()}
        triggers = [t for t in triggers if t.get("category") in allowed]

    skills = load_skills(Path(args.skills_dir))
    skill_names = {s.folder for s in skills}
    missing = sorted({t["expected_skill"] for t in triggers if t["expected_skill"] and t["expected_skill"] not in skill_names})
    if missing:
        print(f"Warning: triggers reference missing skills in {args.skills_dir}: {missing}", file=sys.stderr)

    predictions: list[dict[str, Any]] = []
    if args.mode == "offline":
        router = OfflineRouter(skills, threshold=args.threshold)
        for t in triggers:
            pred, top5 = router.rank(t["query"])
            predictions.append({"id": t["id"], "expected": t["expected_skill"], "predicted": pred, "top5": top5, "query": t["query"], "category": t.get("category")})
    else:
        fn = route_claude if args.mode == "claude" else route_openai
        model_name = args.model or ("sonnet" if args.mode == "claude" else "gpt-4o-mini")

        def _eval_one(t: dict[str, Any]) -> dict[str, Any]:
            pred, top5 = fn(skills, t["query"], model=model_name)
            return {"id": t["id"], "expected": t["expected_skill"], "predicted": pred, "top5": top5, "query": t["query"], "category": t.get("category")}

        if args.workers > 1:
            with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
                predictions = list(pool.map(_eval_one, triggers))
        else:
            predictions = [_eval_one(t) for t in triggers]

    metrics = compute_metrics(triggers, predictions)
    report = {
        "skills_dir": args.skills_dir,
        "mode": args.mode,
        "threshold": args.threshold if args.mode == "offline" else None,
        "metrics": metrics,
        "predictions": predictions,
    }

    if args.json:
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Trigger eval ({args.mode}) on {args.skills_dir} ({metrics['total_queries']} queries)")
    print(
        f"  Top-1 accuracy:      {metrics['top1_accuracy'] * 100:.1f}%\n"
        f"  Top-3 recall:        {metrics['top3_recall'] * 100:.1f}%\n"
        f"  Macro F1:            {metrics['macro_f1'] * 100:.1f}%\n"
        f"  Near-miss accuracy:  {metrics['near_miss_accuracy'] * 100:.1f}% ({metrics['near_miss_total']} queries)\n"
        f"  Negative accuracy:   {metrics['negative_accuracy'] * 100:.1f}% ({metrics['negative_total']} queries)"
    )
    if metrics["top_confusions"]:
        print("  Top confusions:")
        for c in metrics["top_confusions"][:10]:
            print(f"    - expected {c['expected']} -> got {c['predicted']} ({c['count']}x)")
    if args.show_misses:
        print("\n  Misrouted queries:")
        for p in predictions:
            if p["predicted"] != p["expected"]:
                top3 = ", ".join(f"{n}:{s:.2f}" for n, s in p["top5"][:3])
                print(f"    [{p['id']}] exp={p['expected']} got={p['predicted']} ({top3})\n      {p['query']}")

    exit_code = 0
    if args.min_top1 is not None and metrics["top1_accuracy"] < args.min_top1:
        print(f"FAIL: Top-1 accuracy {metrics['top1_accuracy']:.4f} < {args.min_top1:.4f}", file=sys.stderr)
        exit_code = 1
    if args.min_macro_f1 is not None and metrics["macro_f1"] < args.min_macro_f1:
        print(f"FAIL: Macro F1 {metrics['macro_f1']:.4f} < {args.min_macro_f1:.4f}", file=sys.stderr)
        exit_code = 1
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
