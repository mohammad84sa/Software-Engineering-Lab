import tempfile
import unittest
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from parking import ParkingError, ParkingLot, Vehicle, calculate_fee, normalize_plate, parse_datetime


class ParkingTests(unittest.TestCase):
    def setUp(self):
        self.entry = datetime(2026, 12, 20, 9, 0)
        self.vehicle = Vehicle("ABC 123", self.entry)

    def fee(self, hours=0, minutes=0, seconds=0):
        return calculate_fee(self.vehicle, self.entry + timedelta(hours=hours, minutes=minutes, seconds=seconds))

    def test_entry_fee_at_zero_duration(self):
        self.assertEqual(self.fee().total, Decimal("20.00"))

    def test_one_hour(self):
        self.assertEqual(self.fee(hours=1).total, Decimal("30.00"))

    def test_fractional_hour_prorated(self):
        self.assertEqual(self.fee(hours=1, minutes=30).total, Decimal("35.00"))

    def test_exactly_eight_hours_no_discount(self):
        receipt = self.fee(hours=8)
        self.assertEqual(receipt.total, Decimal("100.00"))
        self.assertEqual(receipt.discount_rate, Decimal("0"))

    def test_one_second_more_than_eight_hours_discount(self):
        receipt = self.fee(hours=8, seconds=1)
        self.assertEqual(receipt.discount_rate, Decimal("0.20"))

    def test_nine_hours_discount_on_total_including_entry(self):
        receipt = self.fee(hours=9)
        self.assertEqual(receipt.subtotal, Decimal("110"))
        self.assertEqual(receipt.discount, Decimal("22.00"))
        self.assertEqual(receipt.total, Decimal("88.00"))

    def test_overnight_duration(self):
        item = Vehicle("AB", datetime(2026, 12, 20, 23, 0))
        result = calculate_fee(item, datetime(2026, 12, 21, 1, 30))
        self.assertEqual(result.total, Decimal("45.00"))

    def test_invalid_earlier_exit(self):
        with self.assertRaises(ParkingError):
            calculate_fee(self.vehicle, self.entry - timedelta(seconds=1))

    def test_duplicate_and_unknown_plate(self):
        lot = ParkingLot()
        lot.register("ABC 123", self.entry)
        with self.assertRaises(ParkingError):
            lot.register(" abc   123 ", self.entry)
        with self.assertRaises(ParkingError):
            lot.checkout("not found", self.entry)
        self.assertEqual(len(lot.active), 1)

    def test_invalid_checkout_preserves_vehicle(self):
        lot = ParkingLot()
        lot.register(self.vehicle.plate, self.entry)
        with self.assertRaises(ParkingError):
            lot.checkout(self.vehicle.plate, self.entry-timedelta(hours=1))
        self.assertEqual(len(lot.active), 1)

    def test_checkout_removes_correct_vehicle(self):
        lot = ParkingLot()
        lot.register("AB 123", self.entry)
        lot.register("XY 789", self.entry)
        lot.checkout("AB 123", self.entry+timedelta(hours=1))
        self.assertEqual([vehicle.plate for vehicle in lot.active], ["XY 789"])

    def test_persistence_reload_and_removal(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"parking.json"
            lot = ParkingLot(path)
            lot.register("AB 123", self.entry)
            restored = ParkingLot(path)
            self.assertEqual(restored.active[0].entry, self.entry)
            restored.checkout("AB 123", self.entry+timedelta(hours=9))
            self.assertEqual(ParkingLot(path).active, ())

    def test_save_failure_does_not_change_active_list(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"parking.json"
            lot = ParkingLot(path)
            lot.register("AB 123", self.entry)
            with patch("parking.os.replace", side_effect=OSError("test failure")):
                with self.assertRaises(OSError):
                    lot.checkout("AB 123", self.entry+timedelta(hours=1))
            self.assertEqual(len(lot.active), 1)
            self.assertEqual(len(ParkingLot(path).active), 1)

    def test_corrupt_storage_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/"parking.json"
            path.write_text("invalid json", encoding="utf-8")
            with self.assertRaises(ParkingError):
                ParkingLot(path)
            self.assertEqual(path.read_text(encoding="utf-8"), "invalid json")

    def test_normalize_persian_plate_digits(self):
        self.assertEqual(normalize_plate(" ۱۲ ب ۳۴۵ "), "12 ب 345")

    def test_persian_datetime_digits(self):
        self.assertEqual(parse_datetime("۲۰۲۶-۱۲-۲۰ ۰۹:۰۰"), self.entry)

    def test_parse_datetime(self):
        self.assertEqual(parse_datetime("2026-12-20 09:00"), self.entry)
        with self.assertRaises(ParkingError):
            parse_datetime("09:00")


if __name__ == "__main__":
    unittest.main()
