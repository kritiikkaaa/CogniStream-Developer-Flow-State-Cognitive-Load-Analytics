import { BarChart, Card } from "@tremor/react";

import { RAW_FIXTURE_PREVIEW, SOURCE_READINESS } from "../data/dashboardPreview";

/** Renders the Day 7 static shell without calling a backend or calculating analytics. */
export function Dashboard() {
  return (
    <main className="mx-auto min-h-screen max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      <header className="mb-8 flex flex-col gap-4 border-b border-slate-200 pb-8 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-700">
            Developer-experience analytics
          </p>
          <h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-950">
            CogniStream dashboard scaffold
          </h1>
          <p className="mt-3 max-w-3xl text-sm leading-6 text-slate-600">
            This Week 1 interface previews synthetic source readiness only. It does not infer
            cognitive state or report productivity.
          </p>
        </div>
        <span
          className="w-fit rounded-full bg-cyan-50 px-3 py-1 text-sm font-medium text-cyan-800 ring-1 ring-inset ring-cyan-700/20"
          data-testid="synthetic-data-label"
        >
          Synthetic data preview
        </span>
      </header>

      <section aria-labelledby="source-readiness-heading">
        <div className="mb-4">
          <h2 id="source-readiness-heading" className="text-xl font-semibold text-slate-900">
            Week 1 source readiness
          </h2>
          <p className="mt-1 text-sm text-slate-600">
            Each source remains raw and source-shaped until the scheduled Week 2 normalization
            and storage work.
          </p>
        </div>

        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          {SOURCE_READINESS.map((source) => (
            <Card key={source.source} className="border border-slate-200 shadow-sm">
              <p className="text-sm font-semibold text-slate-900">{source.label}</p>
              <p className="mt-3 text-3xl font-semibold tracking-tight text-slate-950">
                {source.recordCount}
              </p>
              <p className="mt-1 text-sm text-slate-600">fixture records</p>
              <p className="mt-4 text-sm leading-5 text-slate-600">{source.eventSummary}</p>
              <p className="mt-4 text-xs font-medium text-emerald-700">{source.status}</p>
            </Card>
          ))}
        </div>
      </section>

      <section className="mt-8 grid gap-6 lg:grid-cols-[minmax(0,2fr)_minmax(18rem,1fr)]">
        <Card className="border border-slate-200 shadow-sm">
          <h2 className="text-lg font-semibold text-slate-900">Raw mock-event preview</h2>
          <p className="mt-1 text-sm leading-6 text-slate-600">
            This chart is a component-rendering check based on committed fixture sizes. It is not
            an analytical dashboard result.
          </p>
          <BarChart
            className="mt-6 h-64"
            data={RAW_FIXTURE_PREVIEW}
            index="source"
            categories={["Fixture records"]}
            colors={["cyan"]}
            showAnimation={false}
            showLegend={false}
            yAxisWidth={38}
          />
        </Card>

        <Card className="border border-amber-200 bg-amber-50 shadow-sm">
          <h2 className="text-lg font-semibold text-slate-900">Analytics intentionally pending</h2>
          <p className="mt-3 text-sm leading-6 text-slate-700">
            ClickHouse deployment, validated transformations, baseline supporting metrics, and
            backend integration are scheduled for later days. This page makes no flow-state,
            cognitive-load, or productivity claim.
          </p>
        </Card>
      </section>
    </main>
  );
}
