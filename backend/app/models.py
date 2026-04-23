from datetime import date
from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field


class Role(StrEnum):
    executive = "executive"
    analyst = "analyst"
    partner = "partner"


class Region(StrEnum):
    americas = "Americas"
    emea = "EMEA"
    apac = "APAC"
    latin_america = "Latin America"


class Product(StrEnum):
    core_air = "Core Air"
    co_brand_card = "Co-brand Card"
    hotel_bundle = "Hotel Bundle"
    retail_marketplace = "Retail Marketplace"


class Segment(StrEnum):
    enterprise = "Enterprise"
    leisure = "Leisure"
    small_business = "Small Business"
    premium = "Premium"


MetricName = Literal[
    "active_members",
    "bookings",
    "points_redeemed",
    "tier_upgrades",
    "partner_contribution",
    "benefit_usage",
    "conversion_rate",
    "churn_risk",
    "loyalty_revenue",
]

DimensionName = Literal["region", "product", "segment", "tier"]


class DashboardFilters(BaseModel):
    start_date: date | None = None
    end_date: date | None = None
    region: Region | None = None
    product: Product | None = None
    segment: Segment | None = None


class KPI(BaseModel):
    key: MetricName
    label: str
    value: float
    unit: Literal["count", "points", "currency", "percent"]
    previous_value: float
    delta_percent: float
    direction: Literal["up", "down", "flat"]
    executive_note: str


class TrendPoint(BaseModel):
    period: date
    value: float
    previous_value: float


class BreakdownRow(BaseModel):
    dimension: str
    value: float
    previous_value: float
    delta_percent: float


class ExecutiveSummary(BaseModel):
    headline: str
    highlights: list[str]
    risks: list[str]
    recommended_actions: list[str]


class Anomaly(BaseModel):
    metric: MetricName
    dimension: DimensionName
    segment: str
    delta_percent: float
    severity: Literal["low", "medium", "high"]
    narrative: str
    recommended_action: str


class ChartExplanation(BaseModel):
    metric: MetricName
    dimension: DimensionName
    headline: str
    explanation: str
    drivers: list[BreakdownRow]
    recommended_actions: list[str]


class WeeklyBrief(BaseModel):
    title: str
    period_start: date
    period_end: date
    narrative: str
    wins: list[str]
    risks: list[str]
    recommended_actions: list[str]
    anomalies: list[Anomaly]


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    filters: DashboardFilters = Field(default_factory=DashboardFilters)
    role: Role = Role.executive


class AskResponse(BaseModel):
    question: str
    intent: str
    answer: str
    confidence: float
    filters: DashboardFilters
    sql_template: str
    rows: list[dict[str, float | int | str]]
    chart: dict[str, str] | None = None
    guardrails: list[str]


class SavedViewIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    filters: DashboardFilters
    role: Role = Role.executive


class SavedView(SavedViewIn):
    id: str
