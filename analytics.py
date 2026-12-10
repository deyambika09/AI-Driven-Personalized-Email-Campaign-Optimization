"""Campaign KPI calculations and charts."""
import database


def rate(numerator, denominator):
    return round((numerator / denominator) * 100, 2) if denominator else 0.0


def show_dashboard():
    overall, campaigns, recent = database.get_analytics()
    total = overall["total"]
    opens = overall["opens"]
    clicks = overall["clicks"]
    conversions = overall["conversions"]
    print("\n===== EMAIL CAMPAIGN ANALYTICS =====")
    print(f"Prepared/sent logs: {total} | Opens: {opens} | Clicks: {clicks} | Conversions: {conversions}")
    print(f"Open rate: {rate(opens, total)}% | CTR: {rate(clicks, total)}% | Conversion rate: {rate(conversions, total)}%")
    print("\nCampaign breakdown:")
    for row in campaigns:
        print(f"{row['campaign_id']} | {row['campaign_name']} | Variant {row['variant']} | sent/logs {row['total']} | open {rate(row['opens'], row['total'])}% | CTR {rate(row['clicks'], row['total'])}%")

    try:
        import matplotlib.pyplot as plt
        labels = ["Logs", "Opens", "Clicks", "Conversions"]
        values = [total, opens, clicks, conversions]
        plt.figure(figsize=(8, 4))
        plt.bar(labels, values)
        plt.title("Email Campaign Performance")
        plt.ylabel("Count")
        plt.tight_layout()
        plt.show()
    except ImportError:
        print("Install matplotlib to display charts.")
    return overall, campaigns, recent
