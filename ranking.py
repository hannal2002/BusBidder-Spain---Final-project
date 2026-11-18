#Calculate points
from datetime import datetime

#The 4 criteria stated in the assignment
CRITERIA = {"price", "duration", "time", "flexibility"}

def rank_offers(offers, request, weights):
    if set(weights) != set(CRITERIA): #The weights need to contain the four criteria
        raise ValueError("Invalid criteria")

    if any(w < 0 for w in weights.values()):
        raise ValueError("Weights cannot be negative") #Weights can't be negative

    if abs(sum(weights.values()) - 1.0) > 0.000001: #By doing this it's a tolerance by one in a million. Details for it to work better
        raise ValueError("Weights must total 1.0") 

    if not offers: #If no offers are ranked, just return nothing. No need to caculate
        return []

    #Use the traveller's budget and a fixed duration limit
    max_price = request.max_budget
    max_duration = 1440 #24 hrs in minutes

    #Chosen times
    preferred_hours = {
        "morning": 9,
        "afternoon": 15,
        "evening": 19,
        "night": 23
    }

    #Correct time from dictionary
    preferred_hour = preferred_hours[request.preferred_time.lower()]
    results = []

    #Normalize for being able to compare and calculate by scores
    for offer in offers:
        #Will get scores based on limit of budget and duration decided
        price = max(0, 100 * (1 - offer.price_euro / max_price)) #Score can never be negative. Should already be filtered though
        duration = max(0, 100 * (1 - offer.duration_minutes / max_duration))

        #Every departure in same hour is treated equal with this
        departure_hour = datetime.strptime(
            offer.departure_time, "%H:%M"
        ).hour
    
        difference = abs(departure_hour - preferred_hour)
        #Calculations for nightly departure especially, to get this correct. Since we calculate based on 24 hrs
        difference = min(difference, 24 - difference)
        #Biggest distance possible in 24hrs is 12 hrs. Used as the normalizing value
        time = 100 * (1 - difference / 12)

        #Chosen 50 because 50+50 is 100. Chaneability and refundability is equally important
        flexibility = (
            50 * offer.fare_conditions.changeable
            + 50 * offer.fare_conditions.refundable
        )

        #Collect all scores
        scores = {
            "price": price,
            "duration": duration,
            "time": time,
            "flexibility": flexibility
        }

        #Calculate scores and chosen weights
        total = sum(
            scores[key] * weights[key] for key in weights
        )

        results.append((offer, round(total, 2), scores))

    
    return sorted(
        results,
        key=lambda item: (-item[1], item[0].price_euro, item[0].offer_id)
    )
