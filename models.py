#definere klassene

#The initial three classes
class Offer:
    def __init__(self, offer_id, company_id, destination_id, price_euro, fare_conditions, travel_date, departure_time, arrival_time, duration_minutes, transfers, available_seats, rating):
        self.offer_id = offer_id
        self.company_id = company_id
        self.destination_id = destination_id
        self.price_euro = price_euro
        self.fare_conditions = fare_conditions #Composition
        self.travel_date = travel_date
        self.departure_time = departure_time
        self.arrival_time = arrival_time
        self.duration_minutes = duration_minutes
        self.transfers = transfers
        self.available_seats = available_seats
        self.rating = rating

class TravellerRequest:
    def __init__(self, destination_id, start_date, end_date, max_budget, max_transfers, preferred_time):
        self.destination_id = destination_id
        self.start_date = start_date
        self.end_date = end_date
        self.max_budget = max_budget
        self.max_transfers = max_transfers
        self.preferred_time = preferred_time


class Booking:
    def __init__(self, booking_id, offer, passenger_name):
        self.booking_id = booking_id
        self.offer = offer
        self.passenger_name = passenger_name
        self.status = "pending" #Blir confirmed når man oppretter en booking. Lagrer statusen i objektet


#Adding other classes
class FareConditions:
    def __init__(self, changeable, refundable, luggage_kg):
        self.changeable = changeable
        self.refundable = refundable
        self.luggage_kg = luggage_kg

