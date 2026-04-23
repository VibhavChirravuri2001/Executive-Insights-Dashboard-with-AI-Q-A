from __future__ import annotations

from datetime import date, timedelta

from app.models import Product, Region, Segment

TIERS = ["Base", "Silver", "Gold", "Platinum"]


def week_starts() -> list[date]:
    start = date(2025, 10, 6)
    return [start + timedelta(days=7 * index) for index in range(24)]


def build_seed_rows() -> list[dict[str, float | int | str | date]]:
    rows: list[dict[str, float | int | str | date]] = []
    regions = list(Region)
    products = list(Product)
    segments = list(Segment)

    for week_index, week_start in enumerate(week_starts()):
        seasonality = 1 + (0.08 if week_index in {8, 9, 10, 18, 19} else 0)
        if week_index in {15, 16}:
            seasonality -= 0.07

        for region_index, region in enumerate(regions):
            for product_index, product in enumerate(products):
                for segment_index, segment in enumerate(segments):
                    base = 8800 + region_index * 870 + product_index * 510 + segment_index * 390
                    enterprise_lift = 1.18 if segment == Segment.enterprise else 1
                    partner_lift = 1.22 if product != Product.core_air else 0.82
                    trend = 1 + week_index * 0.006
                    bookings_shock = (
                        0.82
                        if week_index == 16
                        and region == Region.emea
                        and segment == Segment.enterprise
                        else 1
                    )
                    conversion_shock = (
                        0.84
                        if week_index == 17
                        and region == Region.latin_america
                        and product == Product.core_air
                        else 1
                    )

                    active_members = round(base * enterprise_lift * trend * seasonality)
                    bookings = round(active_members * 0.108 * bookings_shock)
                    conversion_rate = round(
                        (0.112 + region_index * 0.006 - segment_index * 0.004)
                        * conversion_shock,
                        4,
                    )
                    points_redeemed = round(bookings * (6800 + product_index * 850) * partner_lift)
                    tier_upgrades = round(active_members * (0.009 + segment_index * 0.0015))
                    partner_contribution = round(bookings * (120 + product_index * 58) * partner_lift)
                    benefit_usage = round(bookings * (1.55 + region_index * 0.12))
                    churn_risk = round(0.068 + segment_index * 0.009 + max(0, 0.12 - conversion_rate) / 5, 4)
                    loyalty_revenue = round(bookings * (265 + product_index * 48) * enterprise_lift)

                    rows.append(
                        {
                            "week_start": week_start,
                            "region": region.value,
                            "product": product.value,
                            "segment": segment.value,
                            "tier": TIERS[(region_index + product_index + segment_index) % len(TIERS)],
                            "active_members": active_members,
                            "bookings": bookings,
                            "points_redeemed": points_redeemed,
                            "tier_upgrades": tier_upgrades,
                            "partner_contribution": partner_contribution,
                            "benefit_usage": benefit_usage,
                            "conversion_rate": conversion_rate,
                            "churn_risk": churn_risk,
                            "loyalty_revenue": loyalty_revenue,
                        }
                    )

    return rows


SEED_ROWS = build_seed_rows()
