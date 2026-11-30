import assert from "node:assert/strict";
import { test } from "node:test";

import { formatPrice } from "../.test-build/format-price.js";

test("formats a trip price with its currency", () => {
  assert.equal(formatPrice(1200, "EUR", "en-US"), "€1,200");
});

test("supports other currencies", () => {
  assert.equal(formatPrice(850, "USD", "en-US"), "$850");
});
