CREATE TABLE IF NOT EXISTS loyalty_weekly_metrics (
  week_start DATE NOT NULL,
  region TEXT NOT NULL,
  product TEXT NOT NULL,
  segment TEXT NOT NULL,
  tier TEXT NOT NULL,
  active_members INTEGER NOT NULL,
  bookings INTEGER NOT NULL,
  points_redeemed BIGINT NOT NULL,
  tier_upgrades INTEGER NOT NULL,
  partner_contribution NUMERIC(14, 2) NOT NULL,
  benefit_usage INTEGER NOT NULL,
  conversion_rate NUMERIC(8, 4) NOT NULL,
  churn_risk NUMERIC(8, 4) NOT NULL,
  loyalty_revenue NUMERIC(14, 2) NOT NULL
);

INSERT INTO loyalty_weekly_metrics (
  week_start,
  region,
  product,
  segment,
  tier,
  active_members,
  bookings,
  points_redeemed,
  tier_upgrades,
  partner_contribution,
  benefit_usage,
  conversion_rate,
  churn_risk,
  loyalty_revenue
) VALUES
  ('2026-02-02', 'Americas', 'Core Air', 'Enterprise', 'Gold', 142500, 16320, 91008000, 1496, 1615680.00, 25296, 0.1160, 0.0710, 5116320.00),
  ('2026-02-02', 'EMEA', 'Core Air', 'Enterprise', 'Gold', 134200, 14980, 83588400, 1409, 1483020.00, 24717, 0.1080, 0.0790, 4691240.00),
  ('2026-02-09', 'Americas', 'Co-brand Card', 'Premium', 'Platinum', 118300, 14130, 132540270, 1360, 3071190.00, 22608, 0.1190, 0.0800, 4422690.00),
  ('2026-02-09', 'APAC', 'Hotel Bundle', 'Leisure', 'Silver', 109900, 12680, 125674880, 1154, 2853000.00, 21810, 0.1210, 0.0750, 3918120.00),
  ('2026-02-16', 'EMEA', 'Core Air', 'Enterprise', 'Gold', 137600, 12690, 70738200, 1445, 1256310.00, 20939, 0.1060, 0.0840, 3971970.00),
  ('2026-02-16', 'Latin America', 'Core Air', 'Leisure', 'Base', 99300, 9820, 54735600, 998, 972180.00, 17087, 0.1010, 0.0900, 2602300.00),
  ('2026-02-23', 'Americas', 'Retail Marketplace', 'Premium', 'Platinum', 120800, 14620, 151331760, 1389, 3947400.00, 23684, 0.1200, 0.0790, 5987420.00),
  ('2026-02-23', 'EMEA', 'Hotel Bundle', 'Enterprise', 'Platinum', 139700, 15190, 150559280, 1517, 3417750.00, 25215, 0.1090, 0.0820, 5524110.00),
  ('2026-03-02', 'APAC', 'Co-brand Card', 'Small Business', 'Gold', 116100, 13740, 128882520, 1277, 2986380.00, 23770, 0.1220, 0.0830, 4300620.00),
  ('2026-03-02', 'Latin America', 'Core Air', 'Enterprise', 'Silver', 121600, 12790, 71368200, 1277, 1266210.00, 23022, 0.1020, 0.0910, 4003270.00),
  ('2026-03-09', 'Americas', 'Hotel Bundle', 'Premium', 'Platinum', 124900, 15180, 150460560, 1436, 3415500.00, 24288, 0.1210, 0.0780, 5525520.00),
  ('2026-03-09', 'EMEA', 'Retail Marketplace', 'Enterprise', 'Platinum', 144300, 15740, 162927960, 1567, 4249800.00, 25971, 0.1100, 0.0810, 6443340.00),
  ('2026-03-16', 'APAC', 'Core Air', 'Enterprise', 'Gold', 146900, 16510, 92125800, 1542, 1634490.00, 28562, 0.1230, 0.0730, 5170630.00),
  ('2026-03-16', 'Latin America', 'Co-brand Card', 'Premium', 'Gold', 111400, 12460, 116878080, 1281, 2701020.00, 22428, 0.1040, 0.0890, 3899980.00)
ON CONFLICT DO NOTHING;

CREATE MATERIALIZED VIEW IF NOT EXISTS mv_loyalty_weekly_metrics AS
SELECT
  week_start,
  region,
  product,
  segment,
  tier,
  SUM(active_members) AS active_members,
  SUM(bookings) AS bookings,
  SUM(points_redeemed) AS points_redeemed,
  SUM(tier_upgrades) AS tier_upgrades,
  SUM(partner_contribution) AS partner_contribution,
  SUM(benefit_usage) AS benefit_usage,
  AVG(conversion_rate) AS conversion_rate,
  AVG(churn_risk) AS churn_risk,
  SUM(loyalty_revenue) AS loyalty_revenue
FROM loyalty_weekly_metrics
GROUP BY week_start, region, product, segment, tier;

CREATE MATERIALIZED VIEW IF NOT EXISTS mv_loyalty_executive_scorecard AS
SELECT
  MIN(week_start) AS period_start,
  MAX(week_start) AS period_end,
  SUM(active_members) AS active_members,
  SUM(bookings) AS bookings,
  SUM(points_redeemed) AS points_redeemed,
  SUM(tier_upgrades) AS tier_upgrades,
  SUM(partner_contribution) AS partner_contribution,
  SUM(benefit_usage) AS benefit_usage,
  AVG(conversion_rate) AS conversion_rate,
  AVG(churn_risk) AS churn_risk,
  SUM(loyalty_revenue) AS loyalty_revenue
FROM loyalty_weekly_metrics;

CREATE INDEX IF NOT EXISTS idx_loyalty_weekly_filters
ON loyalty_weekly_metrics (week_start, region, product, segment);
