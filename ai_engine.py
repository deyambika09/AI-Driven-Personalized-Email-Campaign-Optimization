"""Explainable, data-light personalization and campaign optimization helpers."""
import re
import random

PRODUCTS = {
    "technology": ["Wireless Headphones", "Smart Watch", "Laptop Accessories"],
    "fashion": ["Premium Casual Wear", "Everyday Sneakers", "Seasonal Collection"],
    "beauty": ["Skincare Essentials", "Gentle Cleanser", "Hydrating Moisturizer"],
    "fitness": ["Fitness Smart Watch", "Yoga Mat", "Workout Essentials"],
    "books": ["Popular Bestselling Books", "Programming Book Bundle", "Mystery Novel"],
    "food": ["Special Food Collection", "Healthy Snack Box", "Gourmet Gift Set"],
}


def normalize_interest(text):
    return (text or "general").lower().strip()


def recommend_product(interests, purchase_history=""):
    interest = normalize_interest(interests)
    # Avoid repeating a product explicitly mentioned in purchase history when possible.
    candidates = PRODUCTS.get(interest, ["Recommended Collection", "Customer Favorites", "New Arrivals"])
    history = (purchase_history or "").lower()
    for product in candidates:
        if product.lower() not in history:
            return product
    return candidates[0]


def subject_variants(name, interest):
    interest = interest.strip().title() or "your favorite products"
    name = name.strip() or "there"
    return [
        f"{name}, discover new {interest} picks",
        f"A special collection picked for you, {name}",
        f"Your next favorite in {interest} is waiting",
        f"Fresh {interest} finds selected for you",
    ]


def score_subject(subject):
    """Transparent heuristic score (not a trained NLP model or real open-rate prediction)."""
    words = re.findall(r"\b\w+\b", subject)
    length = len(subject)
    score = 50.0
    if 25 <= length <= 60:
        score += 15
    elif length > 90:
        score -= 15
    if 4 <= len(words) <= 11:
        score += 10
    if any(w in subject.lower() for w in ("you", "your", "picked", "special", "discover")):
        score += 10
    if subject.count("!") > 1 or subject.count("?") > 1:
        score -= 10
    if subject.isupper() and subject:
        score -= 15
    return max(0, min(100, round(score, 1)))


def choose_best_subject(variants):
    scored = [(score_subject(s), s) for s in variants]
    scored.sort(reverse=True)
    return scored[0][1], scored


def predict_send_hour(preferred_hour, engagement_hours=None):
    """Use customer's observed engagement-hour mode; fallback to stated preference."""
    if engagement_hours:
        valid = [int(h) for h in engagement_hours if 0 <= int(h) <= 23]
        if valid:
            return max(set(valid), key=valid.count)
    try:
        hour = int(preferred_hour)
        return hour if 0 <= hour <= 23 else 10
    except (TypeError, ValueError):
        return 10


def make_email(name, interest, product):
    return (f"Hello {name},\n\nWe selected something that may interest you. "
            f"Based on your interest in {interest}, we recommend: {product}.\n\n"
            "Explore the collection when convenient.\n\nThank you,\nEmail Campaign Team")


def thompson_choose(stats):
    """Select a variant using Beta(1+opens, 1+non-opens) Thompson sampling.
    stats: {variant: (sent_count, open_count)}. Requires actual tracked data to learn.
    """
    if not stats:
        return "A"
    samples = {}
    for variant, (sent, opens) in stats.items():
        sent = max(0, int(sent)); opens = max(0, min(int(opens), sent))
        samples[variant] = random.betavariate(1 + opens, 1 + sent - opens)
    return max(samples, key=samples.get)
