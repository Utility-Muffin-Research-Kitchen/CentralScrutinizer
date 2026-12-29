import { describe, expect, it } from "vitest";

import { normalizeLanguage } from "./i18n";

describe("normalizeLanguage", () => {
  it.each([
    ["fr_FR", "fr_FR"],
    ["fr-fr", "fr_FR"],
    ["zh_CN", "zh_CN"],
    ["zh-CN", "zh_CN"],
    ["zh", "zh_CN"],
    ["en", "en"],
    ["nl_BE", "en"],
    [undefined, "en"],
  ])("maps %s to %s", (input, expected) => {
    expect(normalizeLanguage(input)).toBe(expected);
  });
});
