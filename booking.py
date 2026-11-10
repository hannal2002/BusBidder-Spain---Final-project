
import csv
import re
import uuid
import logging
from pathlib import Path
from models import Booking

BOOKINGS_FILE = Path("data/bookings.csv")


def valid_booking_reference(reference):
    return bool(re.fullmatch(r"BUS-[A-F0-9]{8}", reference))


def load_bookings():
    if not BOOKINGS_FILE.exists():
        return []

    with open(BOOKINGS_FILE, newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def update_seats(offers):
    bookings = load_bookings()

    for offer in offers:
        booked = sum(
            1 for booking in bookings
            if booking["offer_id"] == str(offer.offer_id)
            and booking["status"] == "confirmed"
        )

        offer.available_seats = max(0, offer.available_seats - booked)


def create_booking(offer, passenger_name):
    if not passenger_name.strip():
        raise ValueError("Passenger name cannot be empty")

    if offer.available_seats <= 0:
        raise ValueError("No seats available")

    # Generate a unique booking reference
    bookings = load_bookings()
    existing_ids = {booking["booking_id"] for booking in bookings}

    booking_id = "BUS-" + uuid.uuid4().hex[:8].upper()

    while booking_id in existing_ids:
        booking_id = "BUS-" + uuid.uuid4().hex[:8].upper()

    if not valid_booking_reference(booking_id):
        raise ValueError("Invalid booking reference")

    # Create booking
    booking = Booking(booking_id, offer, passenger_name.strip())
    booking.status = "confirmed"

    # Save booking to CSV
    BOOKINGS_FILE.parent.mkdir(exist_ok=True)
    new_file = not BOOKINGS_FILE.exists()

    with open(BOOKINGS_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if new_file:
            writer.writerow([
                "booking_id", "offer_id", "passenger_name", "status",
                "changeable", "refundable", "luggage_kg"
            ])

        writer.writerow([
            booking.booking_id,
            offer.offer_id,
            booking.passenger_name,
            booking.status,
            offer.fare_conditions.changeable,
            offer.fare_conditions.refundable,
            offer.fare_conditions.luggage_kg
        ])


    # Update seats after saving
    offer.available_seats -= 1

    logging.info("Booking confirmed: %s", booking.booking_id)

    return booking
