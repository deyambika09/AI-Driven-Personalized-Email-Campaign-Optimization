"""Campaign workflow functions used by the GUI."""
import database
import ai_engine


def create_campaign_with_variants(name, base_content, customer_name="Customer", interest="general"):
    variants = ai_engine.subject_variants(customer_name, interest)
    campaign_ids = []
    for index, subject in enumerate(variants):
        campaign_ids.append(database.create_campaign(
            name=f"{name} - Variant {chr(65 + index)}",
            subject=subject,
            content=base_content,
            variant=chr(65 + index),
        ))
    return campaign_ids


def prepare_personalized_email(customer, campaign):
    product = ai_engine.recommend_product(
        customer.get("interests", ""), customer.get("purchase_history", "")
    )
    subject_options = ai_engine.subject_variants(
        customer.get("name", "Customer"), customer.get("interests", "general")
    )
    subject, scores = ai_engine.choose_best_subject(subject_options)
    hour = ai_engine.predict_send_hour(customer.get("preferred_hour", 10))
    body = ai_engine.make_email(customer.get("name", "Customer"), customer.get("interests", "general"), product)
    log_id = database.log_email(customer["customer_id"], campaign["campaign_id"], subject, product, hour)
    return {"log_id": log_id, "subject": subject, "scores": scores,
            "product": product, "hour": hour, "body": body}
