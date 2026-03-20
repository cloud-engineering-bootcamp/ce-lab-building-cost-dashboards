import boto3
import json
from datetime import datetime, timedelta

ce = boto3.client("ce", region_name="us-east-1")
cw = boto3.client("cloudwatch", region_name="us-east-1")

today = datetime.utcnow().date()
first_of_month = today.replace(day=1)

response = ce.get_cost_and_usage(
    TimePeriod={"Start": first_of_month.isoformat(), "End": today.isoformat()},
    Granularity="MONTHLY",
    Metrics=["UnblendedCost"],
    GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
)

active_services = []
for group in response["ResultsByTime"][0]["Groups"]:
    amount = float(group["Metrics"]["UnblendedCost"]["Amount"])
    if amount > 0.10:
        active_services.append((group["Keys"][0], amount))

active_services.sort(key=lambda x: x[1], reverse=True)

SERVICE_TO_BILLING_NAME = {
    "Amazon Elastic Compute Cloud - Compute": "AmazonEC2",
    "Amazon Simple Storage Service": "AmazonS3",
    "Amazon Relational Database Service": "AmazonRDS",
    "AWS Lambda": "AWSLambda",
    "Amazon DynamoDB": "AmazonDynamoDB",
    "Amazon CloudWatch": "AmazonCloudWatch",
    "Amazon Virtual Private Cloud": "AmazonVPC",
    "AWS Glue": "AWSGlue",
    "AWS Data Transfer": "AWSDataTransfer",
    "Amazon Simple Notification Service": "AmazonSNS",
    "Amazon Simple Queue Service": "AWSQueueService",
    "AWS Key Management Service": "awskms",
    "AWS Secrets Manager": "AWSSecretsManager",
    "AWS Marketplace": "AWSMarketplace",
    "Amazon ElastiCache": "AmazonElastiCache",
}

widgets = [
    {
        "type": "text",
        "x": 0, "y": 0, "width": 24, "height": 1,
        "properties": {
            "markdown": f"# Dynamic Cost Dashboard\n**Generated:** {today.isoformat()} | **Active Services:** {len(active_services)}"
        },
    }
]

y_pos = 1
for i, (svc, amt) in enumerate(active_services[:6]):
    col = (i % 3) * 8
    if i > 0 and i % 3 == 0:
        y_pos += 5

    billing_name = SERVICE_TO_BILLING_NAME.get(svc, svc)
    widgets.append({
        "type": "metric",
        "x": col, "y": y_pos, "width": 8, "height": 5,
        "properties": {
            "title": f"{svc[:30]} (${amt:.2f})",
            "metrics": [
                ["AWS/Billing", "EstimatedCharges", "ServiceName", billing_name,
                 "Currency", "USD", {"stat": "Maximum", "period": 21600}]
            ],
            "view": "timeSeries",
            "region": "us-east-1",
            "yAxis": {"left": {"min": 0}},
        },
    })

dashboard_body = json.dumps({"widgets": widgets})

cw.put_dashboard(DashboardName="DynamicCostDashboard", DashboardBody=dashboard_body)
print(f"Dashboard updated with {len(active_services)} active services")
for svc, amt in active_services[:6]:
    print(f"  {svc}: ${amt:.2f}")
