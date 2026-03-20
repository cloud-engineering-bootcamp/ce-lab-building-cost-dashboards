import boto3
import json
from datetime import datetime, timedelta

ce = boto3.client("ce", region_name="us-east-1")
sns = boto3.client("sns", region_name="us-east-1")

today = datetime.utcnow().date()
first_of_month = today.replace(day=1)
last_week = today - timedelta(days=7)

mtd_response = ce.get_cost_and_usage(
    TimePeriod={"Start": first_of_month.isoformat(), "End": today.isoformat()},
    Granularity="MONTHLY",
    Metrics=["UnblendedCost"],
    GroupBy=[{"Type": "DIMENSION", "Key": "SERVICE"}],
)

services = []
for group in mtd_response["ResultsByTime"][0]["Groups"]:
    service_name = group["Keys"][0]
    amount = float(group["Metrics"]["UnblendedCost"]["Amount"])
    if amount > 0.01:
        services.append((service_name, amount))

services.sort(key=lambda x: x[1], reverse=True)
total_spend = sum(amt for _, amt in services)

html = f"""
<html><body>
<h1>Weekly Cost Report — {today.isoformat()}</h1>
<h2>Month-to-Date: ${total_spend:.2f}</h2>
<table border="1" cellpadding="5">
  <tr><th>Rank</th><th>Service</th><th>Spend</th><th>% of Total</th></tr>
"""

for i, (svc, amt) in enumerate(services[:10], 1):
    pct = (amt / total_spend * 100) if total_spend > 0 else 0
    html += f"  <tr><td>{i}</td><td>{svc}</td><td>${amt:.2f}</td><td>{pct:.1f}%</td></tr>\n"

html += "</table></body></html>"

topic_arn = "arn:aws:sns:us-east-1:YOUR_ACCOUNT_ID:cost-reports"

sns.publish(
    TopicArn=topic_arn,
    Subject=f"Weekly Cost Report — {today.isoformat()}",
    Message=html,
    MessageAttributes={
        "content-type": {"DataType": "String", "StringValue": "text/html"}
    },
)

print(f"Report sent. Total MTD spend: ${total_spend:.2f}")
print(f"Top service: {services[0][0]} at ${services[0][1]:.2f}")
