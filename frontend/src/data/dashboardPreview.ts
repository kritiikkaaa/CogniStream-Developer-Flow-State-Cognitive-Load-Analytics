/**
 * Fixed Week 1 view data for exercising the dashboard shell.
 *
 * These values mirror the two-record sample fixture supplied for each source;
 * they are not ClickHouse queries, productivity scores, or flow measurements.
 */
export type SourceReadiness = {
  readonly source: "github" | "slack" | "vscode_activitywatch" | "jira";
  readonly label: string;
  readonly recordCount: number;
  readonly eventSummary: string;
  readonly status: "Raw mock fixture ready";
};

export const SOURCE_READINESS: readonly SourceReadiness[] = [
  {
    source: "github",
    label: "GitHub",
    recordCount: 2,
    eventSummary: "Repository activity and pull-request metadata",
    status: "Raw mock fixture ready",
  },
  {
    source: "slack",
    label: "Slack",
    recordCount: 2,
    eventSummary: "Notification and automated CI/CD-alert metadata",
    status: "Raw mock fixture ready",
  },
  {
    source: "vscode_activitywatch",
    label: "VSCode Activity Watch",
    recordCount: 2,
    eventSummary: "Coding-session and application-category metadata",
    status: "Raw mock fixture ready",
  },
  {
    source: "jira",
    label: "Jira",
    recordCount: 2,
    eventSummary: "Synthetic ticket-transition metadata",
    status: "Raw mock fixture ready",
  },
] as const;

export const RAW_FIXTURE_PREVIEW = SOURCE_READINESS.map(({ label, recordCount }) => ({
  source: label,
  "Fixture records": recordCount,
}));
