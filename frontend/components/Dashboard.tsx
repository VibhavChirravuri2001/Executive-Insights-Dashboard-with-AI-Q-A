"use client";

import {
  AlertTriangle,
  BarChart3,
  Bookmark,
  Bot,
  CalendarDays,
  Download,
  FileText,
  Filter,
  Plane,
  Search,
  ShieldCheck,
  Sparkles,
  Users
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import { FormEvent, useEffect, useMemo, useState } from "react";

type Role = "executive" | "analyst" | "partner";
type Direction = "up" | "down" | "flat";
type Metric =
  | "active_members"
  | "bookings"
  | "points_redeemed"
  | "tier_upgrades"
  | "partner_contribution"
  | "benefit_usage"
  | "conversion_rate"
  | "churn_risk"
  | "loyalty_revenue";

type Filters = {
  start_date: string;
  end_date: string;
  region: string;
  product: string;
  segment: string;
};

type KPI = {
  key: Metric;
  label: string;
  value: number;
  unit: "count" | "points" | "currency" | "percent";
  previous_value: number;
  delta_percent: number;
  direction: Direction;
  executive_note: string;
};

type TrendPoint = {
  period: string;
  value: number;
  previous_value: number;
};

type BreakdownRow = {
  dimension: string;
  value: number;
  previous_value: number;
  delta_percent: number;
};

type Summary = {
  headline: string;
  highlights: string[];
  risks: string[];
  recommended_actions: string[];
};

type Anomaly = {
  metric: Metric;
  dimension: "region" | "product" | "segment" | "tier";
  segment: string;
  delta_percent: number;
  severity: "low" | "medium" | "high";
  narrative: string;
  recommended_action: string;
};

type ChartExplanation = {
  metric: Metric;
  dimension: "region" | "product" | "segment" | "tier";
  headline: string;
  explanation: string;
  drivers: BreakdownRow[];
  recommended_actions: string[];
};

type WeeklyBrief = {
  title: string;
  period_start: string;
  period_end: string;
  narrative: string;
  wins: string[];
  risks: string[];
  recommended_actions: string[];
  anomalies: Anomaly[];
};

type AskResponse = {
  intent: string;
  answer: string;
  confidence: number;
  sql_template: string;
  rows: Array<Record<string, string | number>>;
  guardrails: string[];
  chart: { type: string; metric: string; dimension: string } | null;
};

type SavedView = {
  id: string;
  name: string;
  filters: Filters;
  role: Role;
};

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

const defaultFilters: Filters = {
  start_date: "2026-02-02",
  end_date: "2026-03-16",
  region: "",
  product: "",
  segment: ""
};

const fallbackKpis: KPI[] = [
  {
    key: "active_members",
    label: "Active members",
    value: 3894200,
    unit: "count",
    previous_value: 3739000,
    delta_percent: 4.15,
    direction: "up",
    executive_note: "Active members are up 4.15%, signaling positive loyalty momentum."
  },
  {
    key: "points_redeemed",
    label: "Points redeemed",
    value: 482940000,
    unit: "points",
    previous_value: 469700000,
    delta_percent: 2.82,
    direction: "up",
    executive_note: "Points redeemed are up 2.82%, signaling healthy program engagement."
  },
  {
    key: "tier_upgrades",
    label: "Tier upgrades",
    value: 42180,
    unit: "count",
    previous_value: 40540,
    delta_percent: 4.05,
    direction: "up",
    executive_note: "Tier upgrades are up 4.05%, supporting premium retention."
  },
  {
    key: "partner_contribution",
    label: "Partner contribution",
    value: 21682000,
    unit: "currency",
    previous_value: 21120000,
    delta_percent: 2.66,
    direction: "up",
    executive_note: "Partner contribution is up 2.66%, with co-brand and hotel programs leading."
  },
  {
    key: "benefit_usage",
    label: "Benefit usage",
    value: 783400,
    unit: "count",
    previous_value: 790100,
    delta_percent: -0.85,
    direction: "down",
    executive_note: "Benefit usage is down 0.85%, with the largest movement visible in breakdowns."
  },
  {
    key: "conversion_rate",
    label: "Conversion rate",
    value: 0.111,
    unit: "percent",
    previous_value: 0.114,
    delta_percent: -2.63,
    direction: "down",
    executive_note: "Conversion rate is down 2.63%, requiring funnel review."
  },
  {
    key: "churn_risk",
    label: "Churn risk",
    value: 0.085,
    unit: "percent",
    previous_value: 0.081,
    delta_percent: 4.94,
    direction: "up",
    executive_note: "Churn risk increased 4.94%, requiring retention follow-up."
  },
  {
    key: "loyalty_revenue",
    label: "Loyalty revenue",
    value: 141240000,
    unit: "currency",
    previous_value: 135980000,
    delta_percent: 3.87,
    direction: "up",
    executive_note: "Loyalty revenue is up 3.87%, signaling positive loyalty momentum."
  }
];

const fallbackTrend: TrendPoint[] = [
  { period: "2026-02-02", value: 23150000, previous_value: 22110000 },
  { period: "2026-02-09", value: 23890000, previous_value: 22500000 },
  { period: "2026-02-16", value: 22920000, previous_value: 23140000 },
  { period: "2026-02-23", value: 24680000, previous_value: 23210000 },
  { period: "2026-03-02", value: 25220000, previous_value: 24050000 },
  { period: "2026-03-09", value: 26090000, previous_value: 24770000 },
  { period: "2026-03-16", value: 26340000, previous_value: 25030000 }
];

const fallbackBreakdown: BreakdownRow[] = [
  { dimension: "Latin America", value: 0.101, previous_value: 0.111, delta_percent: -9.01 },
  { dimension: "EMEA", value: 0.106, previous_value: 0.111, delta_percent: -4.5 },
  { dimension: "Americas", value: 0.116, previous_value: 0.114, delta_percent: 1.75 },
  { dimension: "APAC", value: 0.119, previous_value: 0.116, delta_percent: 2.59 }
];

const fallbackSummary: Summary = {
  headline:
    "Loyalty revenue is up 3.87% versus the previous period, with partner and redemption signals driving the story.",
  highlights: [
    "Points redeemed reached 482,940,000, up 2.82%.",
    "Co-brand Card is the strongest partner contribution driver.",
    "Churn risk is 8.50%, up 4.94%."
  ],
  risks: [
    "EMEA shows the weakest bookings movement versus the comparison period.",
    "Latin America has the lowest conversion trend and should be reviewed for funnel friction."
  ],
  recommended_actions: [
    "Launch targeted retention outreach for high-value members with declining benefit usage.",
    "Review EMEA and Latin America conversion paths for redemption friction and fare competitiveness.",
    "Use partner-funded offers to protect loyalty revenue while bookings recover."
  ]
};

const fallbackAnomalies: Anomaly[] = [
  {
    metric: "conversion_rate",
    dimension: "region",
    segment: "Latin America",
    delta_percent: -9.01,
    severity: "medium",
    narrative: "Conversion rate declined 9.01% for Latin America, creating a risk versus the previous period.",
    recommended_action: "Review Latin America funnel steps, fare competitiveness, and redemption error rates."
  },
  {
    metric: "bookings",
    dimension: "region",
    segment: "EMEA",
    delta_percent: -6.4,
    severity: "low",
    narrative: "Loyalty bookings declined 6.4% for EMEA, creating a risk versus the previous period.",
    recommended_action: "Pair EMEA demand recovery offers with channel and schedule diagnostics."
  }
];

const fallbackWeeklyBrief: WeeklyBrief = {
  title: "Weekly Loyalty Performance Brief",
  period_start: defaultFilters.start_date,
  period_end: defaultFilters.end_date,
  narrative: fallbackSummary.headline,
  wins: fallbackSummary.highlights,
  risks: fallbackSummary.risks,
  recommended_actions: fallbackSummary.recommended_actions,
  anomalies: fallbackAnomalies
};

const fallbackExplanation: ChartExplanation = {
  metric: "loyalty_revenue",
  dimension: "region",
  headline: "Loyalty revenue is up 3.9% in the latest week.",
  explanation:
    "The chart shows loyalty revenue versus the comparison period. EMEA is the largest drag, while Americas is contributing the strongest upside.",
  drivers: fallbackBreakdown,
  recommended_actions: [
    "Review the weakest cohort before changing offers.",
    "Compare the same cut by product and segment before the weekly business review."
  ]
};

const roleLabels: Record<Role, string> = {
  executive: "Executive",
  analyst: "Analyst",
  partner: "Partner"
};

const metricOptions: Array<{ label: string; value: Metric }> = [
  { label: "Loyalty revenue", value: "loyalty_revenue" },
  { label: "Points redeemed", value: "points_redeemed" },
  { label: "Partner contribution", value: "partner_contribution" },
  { label: "Conversion rate", value: "conversion_rate" },
  { label: "Churn risk", value: "churn_risk" }
];

const partnerMetricOptions = new Set<Metric>([
  "points_redeemed",
  "partner_contribution",
  "benefit_usage",
  "conversion_rate"
]);

export function Dashboard() {
  const [role, setRole] = useState<Role>("executive");
  const [filters, setFilters] = useState<Filters>(defaultFilters);
  const [selectedMetric, setSelectedMetric] = useState<Metric>("loyalty_revenue");
  const [kpis, setKpis] = useState<KPI[]>(fallbackKpis);
  const [trend, setTrend] = useState<TrendPoint[]>(fallbackTrend);
  const [breakdown, setBreakdown] = useState<BreakdownRow[]>(fallbackBreakdown);
  const [summary, setSummary] = useState<Summary>(fallbackSummary);
  const [anomalies, setAnomalies] = useState<Anomaly[]>(fallbackAnomalies);
  const [weeklyBrief, setWeeklyBrief] = useState<WeeklyBrief>(fallbackWeeklyBrief);
  const [chartExplanation, setChartExplanation] = useState<ChartExplanation | null>(null);
  const [question, setQuestion] = useState("Why did bookings drop last week?");
  const [answer, setAnswer] = useState<AskResponse | null>(null);
  const [savedViews, setSavedViews] = useState<SavedView[]>([]);
  const [apiState, setApiState] = useState<"live" | "fallback">("fallback");

  const query = useMemo(() => buildQuery(filters), [filters]);

  useEffect(() => {
    if (role === "partner" && !partnerMetricOptions.has(selectedMetric)) {
      setSelectedMetric("partner_contribution");
    }
  }, [role, selectedMetric]);

  useEffect(() => {
    const headers = { "x-user-role": role };

    Promise.all([
      api<KPI[]>(`/api/kpis?${query}`, headers),
      api<TrendPoint[]>(`/api/trends/${selectedMetric}?${query}`, headers),
      api<BreakdownRow[]>(`/api/breakdowns/conversion_rate?dimension=region&${query}`, headers),
      role === "partner" ? Promise.resolve(fallbackSummary) : api<Summary>(`/api/summary?${query}`, headers),
      api<Anomaly[]>(`/api/anomalies?${query}`, headers),
      role === "partner"
        ? Promise.resolve(fallbackWeeklyBrief)
        : api<WeeklyBrief>(`/api/briefs/weekly?${query}`, headers),
      api<SavedView[]>("/api/saved-views", headers)
    ])
      .then(([kpiData, trendData, breakdownData, summaryData, anomalyData, briefData, views]) => {
        setKpis(kpiData);
        setTrend(trendData);
        setBreakdown(breakdownData);
        setSummary(summaryData);
        setAnomalies(anomalyData);
        setWeeklyBrief(briefData);
        setSavedViews(views);
        setApiState("live");
      })
      .catch(() => {
        setApiState("fallback");
      });
  }, [filters, query, role, selectedMetric]);

  async function askQuestion(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    try {
      const response = await fetch(`${API_BASE_URL}/api/ask`, {
        method: "POST",
        headers: {
          "content-type": "application/json"
        },
        body: JSON.stringify({
          question,
          role,
          filters: compactFilters(filters)
        })
      });
      if (!response.ok) {
        throw new Error("Question failed");
      }
      setAnswer((await response.json()) as AskResponse);
      setApiState("live");
    } catch {
      setAnswer({
        intent: "bookings_drop_root_cause",
        answer:
          "Bookings pressure is most visible in EMEA, with enterprise demand and conversion softness driving the decline. Review offer placement, redemption friction, and partner-funded retention campaigns.",
        confidence: 0.86,
        sql_template:
          "SELECT region, segment, product, SUM(bookings) FROM mv_loyalty_weekly_metrics WHERE week_start BETWEEN :start_date AND :end_date GROUP BY region, segment, product;",
        rows: fallbackBreakdown.map((row) => ({ ...row })),
        guardrails: [
          "Questions are routed to approved analytics intents.",
          "Queries are SELECT-only and parameterized.",
          "Role access is checked before running a metric or dimension query."
        ],
        chart: { type: "bar", metric: "bookings", dimension: "region" }
      });
      setApiState("fallback");
    }
  }

  async function explainSelectedChart() {
    const headers = { "x-user-role": role };
    try {
      const response = await api<ChartExplanation>(
        `/api/explain/${selectedMetric}?dimension=region&${query}`,
        headers
      );
      setChartExplanation(response);
      setApiState("live");
    } catch {
      setChartExplanation({ ...fallbackExplanation, metric: selectedMetric });
      setApiState("fallback");
    }
  }

  async function saveCurrentView() {
    const name = `${roleLabels[role]} ${new Date().toLocaleDateString()}`;
    const payload = { name, filters: compactFilters(filters), role };
    try {
      const view = await api<SavedView>("/api/saved-views", undefined, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify(payload)
      });
      setSavedViews((current) => [view, ...current]);
      setApiState("live");
    } catch {
      const view = { id: crypto.randomUUID(), ...payload, filters };
      setSavedViews((current) => [view, ...current]);
      setApiState("fallback");
    }
  }

  const heroKpi = kpis.find((item) => item.key === "loyalty_revenue") ?? kpis[0];
  const activeKpi = kpis.find((item) => item.key === "active_members") ?? kpis[0];

  return (
    <main className="dashboard-shell">
      <header className="topbar">
        <div className="brand-lockup">
          <span className="brand-mark" aria-hidden="true">
            <Plane size={22} />
          </span>
          <div>
            <p>Loyalty Performance Insights</p>
            <h1>Executive command center</h1>
          </div>
        </div>
        <div className="topbar-actions">
          <span className={`api-pill ${apiState}`}>{apiState === "live" ? "API live" : "Demo data"}</span>
          <div className="role-tabs" aria-label="Role">
            {(Object.keys(roleLabels) as Role[]).map((item) => (
              <button
                type="button"
                key={item}
                className={item === role ? "active" : ""}
                onClick={() => setRole(item)}
              >
                {roleLabels[item]}
              </button>
            ))}
          </div>
        </div>
      </header>

      <section className="control-band" aria-label="Dashboard filters">
        <label>
          <CalendarDays size={16} />
          <span>Start</span>
          <input
            type="date"
            value={filters.start_date}
            onChange={(event) => setFilters({ ...filters, start_date: event.target.value })}
          />
        </label>
        <label>
          <CalendarDays size={16} />
          <span>End</span>
          <input
            type="date"
            value={filters.end_date}
            onChange={(event) => setFilters({ ...filters, end_date: event.target.value })}
          />
        </label>
        <SelectFilter
          label="Region"
          value={filters.region}
          options={["Americas", "EMEA", "APAC", "Latin America"]}
          onChange={(value) => setFilters({ ...filters, region: value })}
        />
        <SelectFilter
          label="Product"
          value={filters.product}
          options={["Core Air", "Co-brand Card", "Hotel Bundle", "Retail Marketplace"]}
          onChange={(value) => setFilters({ ...filters, product: value })}
        />
        <SelectFilter
          label="Segment"
          value={filters.segment}
          options={["Enterprise", "Leisure", "Small Business", "Premium"]}
          onChange={(value) => setFilters({ ...filters, segment: value })}
        />
        <button className="icon-command" type="button" onClick={saveCurrentView} title="Save view">
          <Bookmark size={18} />
        </button>
      </section>

      <section className="hero-grid">
        <div className="hero-panel">
          <div className="hero-copy">
            <p className="eyebrow">Airline loyalty analytics</p>
            <h2>{formatValue(heroKpi.value, heroKpi.unit)}</h2>
            <p>{heroKpi.label}</p>
          </div>
          <div className="hero-metrics">
            <MiniStat label="Active members" value={formatValue(activeKpi.value, activeKpi.unit)} icon={Users} />
            <MiniStat
              label="Current period"
              value={`${filters.start_date.slice(5)} to ${filters.end_date.slice(5)}`}
              icon={CalendarDays}
            />
            <MiniStat label="Saved views" value={String(savedViews.length)} icon={Bookmark} />
          </div>
          <div className="route-strip" aria-hidden="true">
            <span />
            <span />
            <span />
            <span />
          </div>
        </div>
        <ExecutiveSummary summary={summary} />
      </section>

      <section className="kpi-grid" aria-label="KPI scorecard">
        {kpis.map((item) => (
          <article className="kpi-card" key={item.key}>
            <div>
              <p>{item.label}</p>
              <strong>{formatValue(item.value, item.unit)}</strong>
            </div>
            <span className={`delta ${item.direction}`}>
              {item.delta_percent > 0 ? "+" : ""}
              {item.delta_percent}%
            </span>
            <small>{item.executive_note}</small>
          </article>
        ))}
      </section>

      <section className="analytics-grid">
        <div className="chart-panel">
          <div className="panel-heading">
            <div>
              <p>Trend</p>
              <h2>{metricOptions.find((item) => item.value === selectedMetric)?.label}</h2>
            </div>
            <div className="chart-tools">
              <select
                value={selectedMetric}
                onChange={(event) => setSelectedMetric(event.target.value as Metric)}
                aria-label="Metric"
              >
                {metricOptions.map((item) => (
                  <option key={item.value} value={item.value}>
                    {item.label}
                  </option>
                ))}
              </select>
              <button type="button" onClick={explainSelectedChart} title="Explain chart">
                <Sparkles size={17} />
              </button>
            </div>
          </div>
          <div className="chart-frame">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={trend}>
                <CartesianGrid stroke="#dbe4dd" strokeDasharray="4 4" />
                <XAxis dataKey="period" tickFormatter={(value) => String(value).slice(5)} />
                <YAxis tickFormatter={(value) => compactNumber(Number(value))} width={72} />
                <Tooltip formatter={(value) => compactNumber(Number(value))} />
                <Area type="monotone" dataKey="previous_value" stroke="#9aa5a1" fill="#dfe8e2" />
                <Area type="monotone" dataKey="value" stroke="#2f6f4e" fill="#7bbf8f" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          {chartExplanation ? (
            <div className="explanation-box">
              <strong>{chartExplanation.headline}</strong>
              <p>{chartExplanation.explanation}</p>
            </div>
          ) : null}
        </div>

        <div className="chart-panel">
          <div className="panel-heading">
            <div>
              <p>Conversion</p>
              <h2>Region decline</h2>
            </div>
            <BarChart3 size={22} />
          </div>
          <div className="chart-frame">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={breakdown}>
                <CartesianGrid stroke="#e3e0d8" strokeDasharray="4 4" />
                <XAxis dataKey="dimension" />
                <YAxis tickFormatter={(value) => `${Number(value).toFixed(2)}`} width={56} />
                <Tooltip />
                <Bar dataKey="value" fill="#bf6f45" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </section>

      <section className="insight-grid">
        <div className="anomaly-panel">
          <div className="panel-heading">
            <div>
              <p>Root cause</p>
              <h2>Anomaly watchlist</h2>
            </div>
            <AlertTriangle size={22} />
          </div>
          <div className="anomaly-list">
            {anomalies.slice(0, 3).map((item) => (
              <article key={`${item.metric}-${item.dimension}-${item.segment}`}>
                <span className={`severity ${item.severity}`}>{item.severity}</span>
                <strong>{item.segment}</strong>
                <p>{item.narrative}</p>
                <small>{item.recommended_action}</small>
              </article>
            ))}
          </div>
        </div>

        <div className="brief-panel">
          <div className="panel-heading">
            <div>
              <p>Auto brief</p>
              <h2>{weeklyBrief.title}</h2>
            </div>
            <FileText size={22} />
          </div>
          <p className="summary-headline">{weeklyBrief.narrative}</p>
          <div className="brief-columns">
            <div>
              <strong>Wins</strong>
              <ul>
                {weeklyBrief.wins.slice(0, 2).map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
            <div>
              <strong>Risks</strong>
              <ul>
                {weeklyBrief.risks.slice(0, 2).map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      </section>

      <section className="workbench-grid">
        <div className="qa-panel">
          <div className="panel-heading">
            <div>
              <p>AI Q&A</p>
              <h2>Ask the dashboard</h2>
            </div>
            <Bot size={22} />
          </div>
          <form onSubmit={askQuestion} className="ask-form">
            <div className="ask-input">
              <Search size={18} />
              <input value={question} onChange={(event) => setQuestion(event.target.value)} />
            </div>
            <button type="submit">
              <Sparkles size={18} />
              Ask
            </button>
          </form>
          <div className="answer-box">
            <p>{answer?.answer ?? "Select a suggested question or ask for a leadership-ready explanation."}</p>
            {answer ? (
              <div className="guardrail-strip">
                <ShieldCheck size={16} />
                <span>{answer.intent}</span>
                <span>{Math.round(answer.confidence * 100)}% confidence</span>
              </div>
            ) : null}
          </div>
          <div className="suggestions">
            {[
              "Why did bookings drop last week?",
              "Show churn trend for enterprise customers",
              "Which region had the worst conversion decline?",
              "Summarize this dashboard for leadership"
            ].map((item) => (
              <button key={item} type="button" onClick={() => setQuestion(item)}>
                {item}
              </button>
            ))}
          </div>
        </div>

        <div className="side-panel">
          <div className="panel-heading">
            <div>
              <p>Views</p>
              <h2>Bookmarks</h2>
            </div>
            <Bookmark size={22} />
          </div>
          <div className="saved-list">
            {savedViews.length === 0 ? (
              <p className="empty-state">No saved views yet.</p>
            ) : (
              savedViews.slice(0, 4).map((view) => (
                <button
                  type="button"
                  key={view.id}
                  onClick={() => {
                    setFilters(normalizeFilters(view.filters));
                    setRole(view.role);
                  }}
                >
                  <span>{view.name}</span>
                  <small>{roleLabels[view.role]}</small>
                </button>
              ))
            )}
          </div>
          <div className="export-actions">
            <a href={`${API_BASE_URL}/api/exports/trend/${selectedMetric}.csv?${query}`}>
              <Download size={17} />
              CSV
            </a>
            <a href={`${API_BASE_URL}/api/exports/board-summary.pdf?${query}`}>
              <FileText size={17} />
              PDF
            </a>
          </div>
        </div>
      </section>
    </main>
  );
}

function SelectFilter({
  label,
  value,
  options,
  onChange
}: {
  label: string;
  value: string;
  options: string[];
  onChange: (value: string) => void;
}) {
  return (
    <label>
      <Filter size={16} />
      <span>{label}</span>
      <select value={value} onChange={(event) => onChange(event.target.value)}>
        <option value="">All</option>
        {options.map((option) => (
          <option key={option} value={option}>
            {option}
          </option>
        ))}
      </select>
    </label>
  );
}

function MiniStat({
  label,
  value,
  icon: Icon
}: {
  label: string;
  value: string;
  icon: LucideIcon;
}) {
  return (
    <div className="mini-stat">
      <Icon size={18} />
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function ExecutiveSummary({ summary }: { summary: Summary }) {
  return (
    <div className="summary-panel">
      <div className="panel-heading">
        <div>
          <p>Brief</p>
          <h2>Leadership summary</h2>
        </div>
        <FileText size={22} />
      </div>
      <p className="summary-headline">{summary.headline}</p>
      <ul>
        {summary.highlights.slice(0, 3).map((item) => (
          <li key={item}>{item}</li>
        ))}
      </ul>
    </div>
  );
}

async function api<T>(path: string, headers?: HeadersInit, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      ...(headers as Record<string, string> | undefined),
      ...(init?.headers as Record<string, string> | undefined)
    },
    cache: "no-store"
  });
  if (!response.ok) {
    throw new Error(`API request failed: ${path}`);
  }
  return (await response.json()) as T;
}

function buildQuery(filters: Filters) {
  const search = new URLSearchParams();
  Object.entries(compactFilters(filters)).forEach(([key, value]) => {
    search.set(key, value);
  });
  return search.toString();
}

function compactFilters(filters: Filters) {
  return Object.fromEntries(Object.entries(filters).filter(([, value]) => Boolean(value)));
}

function normalizeFilters(filters: Partial<Filters>): Filters {
  return {
    start_date: filters.start_date || defaultFilters.start_date,
    end_date: filters.end_date || defaultFilters.end_date,
    region: filters.region || "",
    product: filters.product || "",
    segment: filters.segment || ""
  };
}

function formatValue(value: number, unit: KPI["unit"]) {
  if (unit === "percent") {
    return `${(value * 100).toFixed(1)}%`;
  }
  if (unit === "currency") {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      maximumFractionDigits: 0
    }).format(value);
  }
  if (unit === "points") {
    return `${compactNumber(value)} pts`;
  }
  return compactNumber(value);
}

function compactNumber(value: number) {
  return new Intl.NumberFormat("en-US", {
    notation: "compact",
    maximumFractionDigits: 1
  }).format(value);
}
