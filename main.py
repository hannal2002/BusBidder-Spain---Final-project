import logging
from datetime import datetime

from data_reader import load_offers, load_reference_ids
from models import TravellerRequest
from filtering import filter_offers
from ranking import rank_offers
from booking import update_seats, create_booking

#Traveller profiles. Numbers chosen based on the wishes of the profile type
PROFILES = {
    "1": {"price": 0.60, "duration": 0.20, "time": 0.10, "flexibility": 0.10},
    "2": {"price": 0.15, "duration": 0.40, "time": 0.30, "flexibility": 0.15},
    "3": {"price": 0.20, "duration": 0.15, "time": 0.15, "flexibility": 0.50}
}

#User needs to choose one of the profiles
def choose_weights():
    print("\nChoose traveller profile:")
    print("1. Budget traveller")
    print("2. Business traveller")
    print("3. Flexible traveller")

    choice = input("Choose 1-3: ").strip()

    if choice not in PROFILES:
        raise ValueError("Invalid profile")
    return PROFILES[choice]

#Decorator for logging program start
def log_start(func):
    def wrapper():
        logging.info("Program started")
        return func()
    return wrapper

@log_start
def main():
    #Load CSV data
    companies = load_reference_ids("data/company.csv", "company_id")
    destinations = load_reference_ids("data/destination.csv", "destination_id")
    offers = load_offers("data/offers.csv", companies, destinations)

    update_seats(offers)

    #Expected to be 75 offers
    print("Loaded companies:", len(companies))
    print("Loaded destinations:", len(destinations))
    print("Loaded offers:", len(offers))
    print("\nWelcome to BusBidder Spain!")

    try:
        #Traveller requirements
        print("\nHard constraints: Destination, dates, budget, transfers and available seats.")
        print("Soft preferences: Price, duration, departure time and ticket flexibility.")

        destination = int(input("Destination ID: "))
        start_date = input("Start date (YYYY-MM-DD): ")
        end_date = input("End date (YYYY-MM-DD): ")
        budget = float(input("Maximum budget (EUR): "))
        transfers = int(input("Maximum transfers: "))
        preferred_time = input(
            "Preferred time (morning/afternoon/evening/night): "
        ).strip().lower()

        #Validate input
        datetime.strptime(start_date, "%Y-%m-%d")
        datetime.strptime(end_date, "%Y-%m-%d")

        if start_date > end_date:
            raise ValueError("Start date must be before end date")

        if destination not in destinations:
            raise ValueError("Unknown destination")

        if budget <= 0 or transfers < 0:
            raise ValueError("Invalid budget or transfers")

        if preferred_time not in ("morning", "afternoon", "evening", "night"):
            raise ValueError("Invalid preferred time")

        #Collect everything
        request = TravellerRequest(
            destination_id=destination,
            start_date=start_date,
            end_date=end_date,
            max_budget=budget,
            max_transfers=transfers,
            preferred_time=preferred_time
        )

        #Filter offers
        filtered = filter_offers(offers, request)

        if not filtered:
            print("No matching offers found.")
            return

        #Based on the traveler profile chosen
        weights = choose_weights()

        #Rank offers based on the offers filtered, the users requests, and weights of the chosen profile
        ranked = rank_offers(filtered, request, weights)

        print("\nRanked offers:")

        for offer, score, scores in ranked:
            print(
                f"Offer {offer.offer_id}: "
                f"EUR {offer.price_euro}, "
                f"Duration: {offer.duration_minutes} min, "
                f"Departure: {offer.departure_time}, "
                f"Transfers: {offer.transfers}, "
                f"Score: {score}"
            )
            print(
                "Criteria:",
                {key: round(value, 2) for key, value in scores.items()} #New dictionary that is easy to read
            )

        #Recommendation
        best = ranked[0][0] #First element
        cheapest = min(offer.price_euro for offer, score, scores in ranked)
        fastest = min(offer.duration_minutes for offer, score, scores in ranked)

        print("\nRecommended offer:", best.offer_id)
        print("Reason: Highest weighted score for the selected profile.")
        print("Price:", best.price_euro, "EUR")
        print("Duration:", best.duration_minutes, "minutes")

        #Pros and cons
        if best.price_euro == cheapest:
            print("Advantage: This is one of the cheapest matching offers.")
        elif best.duration_minutes == fastest:
            print("Advantage: This is one of the fastest matching offers.")
        else:
            print("Advantage: Best overall weighted score for this profile.")

        if best.price_euro > cheapest:
            print("Trade-off: A cheaper offer is available.")
        elif best.duration_minutes > fastest:
            print("Trade-off: A faster offer is available.")
        else:
            print("Trade-off: Other criteria may be more important to other travellers.")

        #Optional booking
        choice = input("\nBook an offer? (yes/no): ").strip().lower()

        if choice != "yes":
            print("No booking made.")
            return

        offer_id = int(input("Enter offer ID: "))

        #Can only choose an offer that has succeded the filtering
        selected = next(
            (offer for offer, score, scores in ranked
             if offer.offer_id == offer_id),
            None
        )

        if selected is None:
            print("Invalid offer selection.")
            return

        #Create booking
        name = input("Passenger name: ")
        booking = create_booking(selected, name)

        #Confirm booking
        print("\nBooking confirmed!")
        print("Reference:", booking.booking_id)
        print("Passenger:", booking.passenger_name)
        print("Remaining seats:", selected.available_seats)

    #Error message (not all errors though)
    except ValueError as error:
        print("Invalid input:", error)
        logging.warning("Invalid input: %s", error)

if __name__ == "__main__":
    main()
