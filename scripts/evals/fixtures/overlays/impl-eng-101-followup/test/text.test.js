import { test } from "node:test";
import assert from "node:assert/strict";
import { slugify, titleCase, truncate } from "../src/text.js";

test("titleCase capitalises each word", () => {
  assert.equal(titleCase("hello wORLD"), "Hello World");
  assert.equal(titleCase("  spaced   out "), "Spaced Out");
  assert.equal(titleCase(""), "");
});

test("truncate cuts long text and marks the cut", () => {
  assert.equal(truncate("short", 10), "short");
  assert.equal(truncate("a longer sentence", 10), "a longe...");
});

test("slugify builds a URL slug", () => {
  assert.equal(slugify("Hello, World!"), "hello-world");
  assert.equal(slugify("  --Hello--  "), "hello");
  assert.equal(slugify("a   b"), "a-b");
  assert.equal(slugify(""), "");
  assert.equal(slugify("Don't stop"), "dont-stop");
});
