import { describe, expect, it } from "vitest";

import { RAW_FIXTURE_PREVIEW, SOURCE_READINESS } from "./dashboardPreview";

describe("Week 1 dashboard preview data", () => {
  it("covers every synthetic source implemented in Week 1", () => {
    expect(SOURCE_READINESS.map(({ source }) => source)).toEqual([
      "github",
      "slack",
      "vscode_activitywatch",
      "jira",
    ]);
  });

  it("keeps the preview aligned with the two-record source fixtures", () => {
    expect(RAW_FIXTURE_PREVIEW).toHaveLength(4);
    expect(RAW_FIXTURE_PREVIEW.every((item) => item["Fixture records"] === 2)).toBe(true);
  });

  it("does not label fixture counts as productivity or flow measurements", () => {
    expect(JSON.stringify(SOURCE_READINESS)).not.toMatch(/productivity|flow score/i);
  });
});
