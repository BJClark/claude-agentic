// Small text helpers. No dependencies.

/**
 * Upper-cases the first letter of each whitespace-separated word and lower-cases the rest.
 * @param {string} input
 * @returns {string}
 */
export function titleCase(input) {
  return String(input)
    .split(/\s+/)
    .filter(Boolean)
    .map((word) => word[0].toUpperCase() + word.slice(1).toLowerCase())
    .join(" ");
}

/**
 * Cuts `input` to at most `max` characters, ending with "..." when it was cut.
 * @param {string} input
 * @param {number} max
 * @returns {string}
 */
export function truncate(input, max) {
  const text = String(input);
  if (text.length <= max) return text;
  return text.slice(0, Math.max(0, max - 3)) + "...";
}

/**
 * Turns `input` into a URL slug: lower-case, with each run of characters other than
 * a-z and 0-9 replaced by one hyphen, and no hyphen at either end. Apostrophes are
 * dropped, so "don't" becomes "dont" and not "don-t".
 * @param {string} input
 * @returns {string}
 */
export function slugify(input) {
  return String(input)
    .toLowerCase()
    .replace(/['\u2019]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "");
}
