
import unittest
from types import SimpleNamespace

from filtering import filter_offers
from ranking import rank_offers
from booking import create_booking


class TestBusBidder(unittest.TestCase):

    def setUp(self):
        self.request = SimpleNamespace(
            destination_id=1,
            start_date="2027-03-01",
            end_date="2027-03-31",
            max_budget=100,
            max_transfers=1,
            preferred_time="morning"
        )

        self.offer = SimpleNamespace(
            offer_id=1,
            destination_id=1,
            travel_date="2027-03-10",
            price_euro=50,
            transfers=0,
            available_seats=5,
            duration_minutes=120,
            departure_time="09:00",
            fare_conditions=SimpleNamespace(
                changeable=True,
                refundable=True
            )
        )

    def test_normal(self):
        # The cheaper offer should rank first when price has full weight.
        expensive = SimpleNamespace(**vars(self.offer))
        expensive.offer_id = 2
        expensive.price_euro = 80

        weights = {
            "price": 1.0,
            "duration": 0.0,
            "time": 0.0,
            "flexibility": 0.0
        }

        result = rank_offers(
            [expensive, self.offer], self.request, weights
        )

        self.assertEqual(result[0][0].offer_id, 1)

    def test_invalid(self):
        # An empty passenger name must be rejected.
        with self.assertRaises(ValueError):
            create_booking(self.offer, "")

    def test_missing_data(self):
        # An offer without a travel date should be filtered out.
        self.offer.travel_date = ""

        result = filter_offers([self.offer], self.request)

        self.assertEqual(len(result), 0)

    def test_boundary(self):
        # An offer exactly at the budget limit should be accepted.
        self.offer.price_euro = 100

        result = filter_offers([self.offer], self.request)

        self.assertEqual(len(result), 1)


if __name__ == "__main__":
    unittest.main()
