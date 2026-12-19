import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import { Dashboard } from "./Dashboard";

describe("Dashboard", () => {
  it("renders the synthetic-data boundary and every Week 1 source", () => {
    const markup = renderToStaticMarkup(<Dashboard />);

    expect(markup).toContain("Synthetic data preview");
    expect(markup).toContain("GitHub");
    expect(markup).toContain("Slack");
    expect(markup).toContain("VSCode Activity Watch");
    expect(markup).toContain("Jira");
  });

  it("makes the Day 7 analytical boundary visible", () => {
    const markup = renderToStaticMarkup(<Dashboard />);

    expect(markup).toContain("Analytics intentionally pending");
    expect(markup).toContain("does not infer cognitive state or report productivity");
  });
});
