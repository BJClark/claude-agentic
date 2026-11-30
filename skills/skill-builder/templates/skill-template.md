---
name: SKILL_NAME
description: "WHAT_IT_DOES_THIRD_PERSON (e.g. 'Creates…', 'Audits…'). Use when TRIGGER_CONDITIONS. Triggers on 'PHRASE_1', 'PHRASE_2', 'PHRASE_3'."
model: sonnet
allowed-tools: TOOL_LIST
argument-hint: [ARGUMENT_HINT]
---

# SKILL_TITLE

PURPOSE_IN_ONE_PARAGRAPH: what the skill produces and why it matters. Put the rules that must survive compaction here, near the top.

**Input**: $ARGUMENTS

## Current Context

- **Branch**: !`git branch --show-current 2>/dev/null || true`
- **Last Commit**: !`git log -1 --oneline 2>/dev/null || true`
- **Modified Files**: !`git status --short 2>/dev/null || true`

## Initial Response

1. **If parameters provided**: Read any referenced files completely, then begin Step 1
2. **If no parameters**:
```
I'll help you BRIEF_ACTION_DESCRIPTION.

Please provide:
1. REQUIRED_INPUT_1
2. REQUIRED_INPUT_2

Tip: Invoke directly: `/SKILL_NAME [args]`
```
Then wait for user input.

## Process Steps

### Step 1: FIRST_ACTION_NAME

WHAT_THIS_STEP_DOES and WHY.

1. ACTION_1 (fragile step: give the exact command, e.g. `gh pr view [n] --json title,body`)
2. ACTION_2
3. ACTION_3

### Step 2: SECOND_ACTION_NAME

WHAT_THIS_STEP_DOES.

Get user input using AskUserQuestion:
- **DECISION_LABEL**: QUESTION_TO_ASK
- Options should cover: OPTION_1 (with context), OPTION_2 (with context), OPTION_3 (with context)

Build the options from what you actually found. Don't use generic ones.

### Step 3: THIRD_ACTION_NAME

WHAT_THIS_STEP_DOES.

Write output to `OUTPUT_PATH/YYYY-MM-DD-description.md`, using `${CLAUDE_SKILL_DIR}/templates/TEMPLATE.md` if one exists.

### Step 4: Review & Confirm

Present the results and confirm using AskUserQuestion:
- **Confirm**: Ready to finalize?
- Options should cover: OPTION_TAILORED_TO_RESULT, needs changes, cancel

## Troubleshooting

- **FAILURE_SEEN_IN_BASELINE**: FIX

## Guidelines

Write these as standing rules for the whole task, and say why each one matters.

1. **GUIDELINE_1**: EXPLANATION
2. **GUIDELINE_2**: EXPLANATION
