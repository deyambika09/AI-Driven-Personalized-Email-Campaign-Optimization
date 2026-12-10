"""MySQL data access layer for AI Email Campaign Optimization."""
import mysql.connector
from mysql.connector import Error

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "email_campaign_db"
}


def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def add_customer(name, email, interests, purchase_history="", preferred_hour=10):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO customers (name,email,interests,purchase_history,preferred_hour) VALUES (%s,%s,%s,%s,%s)",
                (name.strip(), email.strip(), interests.strip(), purchase_history.strip(), int(preferred_hour)),
            )
        conn.commit()


def get_customers():
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute("SELECT * FROM customers ORDER BY customer_id DESC")
            return cur.fetchall()


def create_campaign(name, subject, content, variant="A"):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO campaigns (campaign_name,subject_line,email_content,variant) VALUES (%s,%s,%s,%s)",
                (name.strip(), subject.strip(), content.strip(), variant),
            )
            campaign_id = cur.lastrowid
        conn.commit()
        return campaign_id


def get_campaigns():
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute("SELECT * FROM campaigns ORDER BY campaign_id DESC")
            return cur.fetchall()


def log_email(customer_id, campaign_id, subject, product, scheduled_hour, status="prepared"):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO email_logs (customer_id,campaign_id,personalized_subject,recommended_product,scheduled_hour,status) VALUES (%s,%s,%s,%s,%s,%s)",
                (customer_id, campaign_id, subject, product, int(scheduled_hour), status),
            )
            log_id = cur.lastrowid
        conn.commit()
        return log_id


def update_event(log_id, event):
    allowed = {"opened": "opened", "clicked": "clicked", "converted": "converted"}
    if event not in allowed:
        raise ValueError("Unknown event")
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(f"UPDATE email_logs SET {allowed[event]}=1 WHERE log_id=%s", (int(log_id),))
        conn.commit()


def get_analytics():
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute("""SELECT COUNT(*) total,
                COALESCE(SUM(opened),0) opens,
                COALESCE(SUM(clicked),0) clicks,
                COALESCE(SUM(converted),0) conversions
                FROM email_logs""")
            overall = cur.fetchone()
            cur.execute("""SELECT c.campaign_id,c.campaign_name,c.variant,
                COUNT(e.log_id) total,COALESCE(SUM(e.opened),0) opens,
                COALESCE(SUM(e.clicked),0) clicks,COALESCE(SUM(e.converted),0) conversions
                FROM campaigns c LEFT JOIN email_logs e ON c.campaign_id=e.campaign_id
                GROUP BY c.campaign_id,c.campaign_name,c.variant ORDER BY c.campaign_id DESC""")
            campaigns = cur.fetchall()
            cur.execute("SELECT log_id,customer_id,campaign_id,personalized_subject,status,opened,clicked,converted FROM email_logs ORDER BY log_id DESC LIMIT 100")
            recent = cur.fetchall()
            return overall, campaigns, recent


def get_variant_counts():
    with get_connection() as conn:
        with conn.cursor(dictionary=True) as cur:
            cur.execute("""SELECT c.variant,COUNT(e.log_id) sent,
                COALESCE(SUM(e.opened),0) opens,COALESCE(SUM(e.clicked),0) clicks
                FROM campaigns c LEFT JOIN email_logs e ON c.campaign_id=e.campaign_id
                GROUP BY c.variant""")
            return cur.fetchall()
