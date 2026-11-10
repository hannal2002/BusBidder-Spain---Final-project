#Beregne poeng og sortere tilbud
from datetime import datetime


DEFAULT_WEIGHTS = {
    "price": 0.40,
    "duration": 0.25,
    "time": 0.15,
    "flexibility": 0.20
}


def rank_offers(offers, request, weights=None):
    if weights is None:
        weights = DEFAULT_WEIGHTS

    if set(weights) != set(DEFAULT_WEIGHTS):
        raise ValueError("Invalid criteria")

    if any(w < 0 for w in weights.values()):
        raise ValueError("Weights cannot be negative")

    if abs(sum(weights.values()) - 1.0) > 0.000001:
        raise ValueError("Weights must total 1.0")

    if not offers:
        return []

    # Use the traveller's budget and a fixed duration limit
    max_price = request.max_budget
    max_duration = 1440

    preferred_hours = {
        "morning": 9,
        "afternoon": 15,
        "evening": 19,
        "night": 23
    }

    preferred_hour = preferred_hours[request.preferred_time.lower()]
    results = []

    for offer in offers:
        price = max(0, 100 * (1 - offer.price_euro / max_price))
        duration = max(0, 100 * (1 - offer.duration_minutes / max_duration))

        departure_hour = datetime.strptime(
            offer.departure_time, "%H:%M"
        ).hour

        difference = abs(departure_hour - preferred_hour)
        difference = min(difference, 24 - difference)
        time = 100 * (1 - difference / 12)

        flexibility = (
            50 * offer.fare_conditions.changeable
            + 50 * offer.fare_conditions.refundable
        )

        scores = {
            "price": price,
            "duration": duration,
            "time": time,
            "flexibility": flexibility
        }

        total = sum(
            scores[key] * weights[key] for key in weights
        )

        results.append((offer, round(total, 2), scores))

    return sorted(
        results,
        key=lambda item: (-item[1], item[0].price_euro, item[0].offer_id)
    )
