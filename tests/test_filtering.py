
import unittest
from types import SimpleNamespace
from filtering import filter_offers


class TestFiltering(unittest.TestCase):

    def setUp(self):
        self.request = SimpleNamespace(
            destination_id=1,
            start_date="2027-03-01",
            end_date="2027-03-31",
            max_budget=100,
            max_transfers=1
        )

        self.offer = SimpleNamespace(
            destination_id=1,
            travel_date="2027-03-10",
            price_euro=50,
            transfers=0,
            available_seats=5
        )

    def test_normal(self):
        result = filter_offers([self.offer], self.request)
        self.assertEqual(len(result), 1)

    def test_invalid(self):
        self.offer.price_euro = 150
        result = filter_offers([self.offer], self.request)
        self.assertEqual(len(result), 0)

    def test_missing_data(self):
        self.offer.travel_date = ""
        result = filter_offers([self.offer], self.request)
        self.assertEqual(len(result), 0)

    def test_boundary(self):
        self.offer.price_euro = 100
        result = filter_offers([self.offer], self.request)
        self.assertEqual(len(result), 1)


if __name__ == "__main__":
    unittest.main()
