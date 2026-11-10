

def filter_offers(offers, request):
    valid_offers = []

    for offer in offers:
        if offer.destination_id != request.destination_id:
            continue

        if not request.start_date <= offer.travel_date <= request.end_date:
            continue

        if offer.price_euro > request.max_budget:
            continue

        if offer.transfers > request.max_transfers:
            continue

        if offer.available_seats <= 0:
            continue

        valid_offers.append(offer)

    return valid_offers

