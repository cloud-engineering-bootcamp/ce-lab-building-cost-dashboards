# Lab M7.09 - Building Cost Dashboards

## What I Did
- Built an Engineering Cost Dashboard with cost trend, per-service breakdown (EC2, S3, RDS, CloudWatch, DynamoDB, ELB), budget utilization gauge, and alarm status widget
- Built an Executive Summary Dashboard for leadership reporting with total MTD spend, top service, budget utilization %, 30-day trend, and alert status
- Created a weekly cost report template for recurring manual reporting
- Created an automated HTML cost report script using the Cost Explorer API (Extra Mile #1)
- Created a dynamic dashboard builder that adapts to active services (Extra Mile #2)

## Key Findings
- Top cost-driving services: AmazonEC2, AmazonRDS, AmazonCloudWatch (active services confirmed via billing metrics)
- Current budget utilization: tracked via `(EstimatedCharges / 50) * 100` math expression
- Dashboard refresh rate: every 6 hours for billing metrics (period: 21600s)
- Active billing alarm: `Billing-Alert-$10` included in both dashboards

## Widget Rationale

| Widget | Type | Why |
|--------|------|-----|
| Total Estimated Charges | timeSeries | Shows spend trend over the month |
| Current Month Spend | singleValue + sparkline | Quick at-a-glance current state |
| Per-service (EC2, S3, RDS, etc.) | timeSeries | Isolates cost drivers for engineers |
| Spend vs Budget | timeSeries + annotations | Visual threshold lines at $40 (80%) and $50 (100%) |
| Budget Utilization % | gauge | Instantly shows how close to limit |
| Active Cost Alarms | alarm | Single-pane view of all threshold breaches |

## Dashboard Structure

```
dashboards/
  engineering-cost-dashboard.json   # Detailed view for engineers
  executive-summary-dashboard.json  # High-level view for leadership
  build_dynamic_dashboard.py        # Auto-generates dashboard from active services
reports/
  weekly-cost-report-template.md    # Manual weekly report template
  generate_cost_report.py           # Automated HTML report via Cost Explorer + SNS
screenshots/
  engineering-dashboard.png
  executive-dashboard.png
```

## How to Update

**Update budget threshold:** Change the `50` value in math expressions `(m1/50)*100` and annotation `"value": 50` in both dashboard JSON files, then redeploy.

**Add a new service widget:** Copy an existing service widget block, update `ServiceName` and `title`, adjust `x`/`y` coordinates, then redeploy.

**Redeploy dashboards:**
```bash
aws cloudwatch put-dashboard \
  --dashboard-name EngineeringCostDashboard \
  --dashboard-body file://dashboards/engineering-cost-dashboard.json \
  --region us-east-1

aws cloudwatch put-dashboard \
  --dashboard-name ExecutiveCostSummary \
  --dashboard-body file://dashboards/executive-summary-dashboard.json \
  --region us-east-1
```

**Run dynamic dashboard builder:**
```bash
python dashboards/build_dynamic_dashboard.py
```

## Screenshots
- `screenshots/engineering-dashboard.png`
- `screenshots/executive-dashboard.png`
