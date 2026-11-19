import csv
import logging
from datetime import date, datetime
from pathlib import Path
from models import Offer, FareConditions

#Log errors and important events
Path("logs").mkdir(exist_ok=True)
logging.basicConfig(
    filename="logs/app.log",
    level=logging.INFO,
    format="%(levelname)s: %(message)s"
)
class DataError(Exception):
    pass

def read_csv(file_path):
    try:
        with open(file_path, encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file))
    except FileNotFoundError as error:
        logging.error("Missing file: %s", file_path)
        raise DataError(f"File not found: {file_path}") from error

def create_offer(row):
    fare = FareConditions(
        changeable=parse_bool(row["changeable"]),
        refundable=parse_bool(row["refundable"]),
        luggage_kg=int(row["luggage_kg"])
    )

    return Offer(
        offer_id=int(row["offer_id"]),
        company_id=int(row["company_id"]),
        destination_id=int(row["destination_id"]),
        price_euro=float(row["price_euro"]),
        fare_conditions=fare,
        travel_date=row["travel_date"],
        departure_time=row["departure_time"],
        arrival_time=row["arrival_time"],
        duration_minutes=int(row["duration_minutes"]),
        transfers=int(row["transfers"]),
        available_seats=int(row["seats"]),
        rating=float(row["rating"])
    )

#Convert text from files to boolean value
def parse_bool(value):
    if value not in ("True", "False"):
        raise DataError(f"Invalid boolean: {value}")
    return value == "True"

#Validating offer, company and destinations is not necessarily needed
def validate_offer(offer, company_ids=None, destination_ids=None):
    if offer.price_euro < 0: #Free tickets are ok
        raise DataError("Negative price")

    if offer.duration_minutes <= 0: #A journey can't last for 0 min
        raise DataError("Invalid duration")

    if offer.transfers < 0: #Can't be negative transfers. 0 is direct
        raise DataError("Negative transfers")

    if offer.available_seats <= 0: #Can't offer journeys with no available seats
        raise DataError("No available seats")

    if not 0 <= offer.rating <= 5: #Rating range chosen between 0-5
        raise DataError("Invalid rating")

    if offer.fare_conditions.luggage_kg < 0: #Can't be negative, but can be nothing
        raise DataError("Invalid luggage allowance")

    if company_ids is not None and offer.company_id not in company_ids:#Checks if the company exists
        raise DataError("Unknown company") 

    if destination_ids is not None and offer.destination_id not in destination_ids: #Checks if the destination exists
        raise DataError("Unknown destination")

    #Valid date and time format
    try:
        travel_date = date.fromisoformat(offer.travel_date)
        departure = datetime.strptime(offer.departure_time, "%H:%M") #In this format, hours:minutes
        arrival = datetime.strptime(offer.arrival_time, "%H:%M")
    except ValueError as error:
        raise DataError("Invalid date or time") from error

    #Overnight journeys are allowed. Journey duration matches times for departure and arrival. 
    calculated_duration = ( #Caculate minutes from departure to arrival
        (arrival - departure).total_seconds() / 60 #Convert to minutes
    ) % 1440
    
    #Compare calulcated travel time with said travel time in CSV file
    if calculated_duration != offer.duration_minutes:
        raise DataError("Inconsistent journey duration")
    return True

#Containing all possible offers 
def load_offers(file_path, company_ids=None, destination_ids=None):
    offers = []

    for row in read_csv(file_path):
        try:
            offer = create_offer(row)
            validate_offer(offer, company_ids, destination_ids)
            offers.append(offer) #Only happens if the creation and validation is ok
        except (DataError, ValueError, TypeError, KeyError) as error: #If invalid offer
            logging.warning("Offer skipped: %s | %s", error, row) 

    logging.info("Loaded %s valid offers", len(offers))
    return offers

#Read ID from CSV
def load_reference_ids(file_path, id_column):
    ids = set()
    for row in read_csv(file_path):
        try:
            value = int(row[id_column])
            if value <= 0 or value in ids: #No negative IDs, no duplicates
                raise ValueError("Invalid or duplicate ID")
            ids.add(value)
        except (ValueError, TypeError, KeyError) as error:
            logging.warning("Invalid reference row: %s | %s", error, row)
    return ids
