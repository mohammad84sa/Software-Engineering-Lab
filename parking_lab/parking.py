"""Parking records, precise elapsed-time billing, and optional local persistence."""
from __future__ import annotations

import json
import os
import tempfile
from dataclasses import dataclass
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ENTRY_FEE = Decimal("20")
HOURLY_FEE = Decimal("10")
DISCOUNT_RATE = Decimal("0.20")
DISCOUNT_THRESHOLD = timedelta(hours=8)
CENT = Decimal("0.01")
DATA_FILE = Path(__file__).resolve().with_name("parking_data.json")


class ParkingError(ValueError):
    """Invalid plate, time, or operation."""


DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


def parse_datetime(text: str) -> datetime:
    """Blank means now. Accept date and local time, including optional seconds."""
    text = text.translate(DIGITS).strip()
    if not text:
        return datetime.now().replace(microsecond=0)
    for pattern in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(text, pattern)
        except ValueError:
            continue
    raise ParkingError("Use YYYY-MM-DD HH:MM or YYYY-MM-DD HH:MM:SS (blank = now).")


def normalize_plate(text: str) -> str:
    """Support English and Persian plates; normalize case, spacing, and digits."""
    if not isinstance(text, str):
        raise ParkingError("Plate must be text.")
    normalized = " ".join(text.translate(DIGITS).strip().upper().split())
    if not normalized or len(normalized) > 40 or not any(c.isalnum() for c in normalized):
        raise ParkingError("Enter a valid plate (1–40 characters).")
    if not all(c.isalnum() or c in " -" for c in normalized):
        raise ParkingError("Plate may contain letters, digits, spaces, and hyphens.")
    return normalized


def money(amount: Decimal) -> str:
    return format(amount.quantize(CENT, rounding=ROUND_HALF_UP), ",.2f")


def duration_text(duration: timedelta) -> str:
    total = duration.days * 86400 + duration.seconds
    hours, remainder = divmod(total, 3600)
    minutes, seconds = divmod(remainder, 60)
    return f"{hours}h {minutes:02}m {seconds:02}s"


@dataclass(frozen=True)
class Vehicle:
    plate: str
    entry: datetime


@dataclass(frozen=True)
class Receipt:
    plate: str
    entry: datetime
    exit: datetime
    duration: timedelta
    hourly_charge: Decimal
    subtotal: Decimal
    discount_rate: Decimal
    discount: Decimal
    total: Decimal


def calculate_fee(vehicle: Vehicle, exit_time: datetime) -> Receipt:
    """Apply precise prorated hourly cost; discount strictly after eight hours."""
    if vehicle.entry.tzinfo is not None or exit_time.tzinfo is not None:
        raise ParkingError("Use local date/time without a timezone.")
    if exit_time < vehicle.entry:
        raise ParkingError("Exit time cannot be earlier than entry time.")
    duration = exit_time - vehicle.entry
    # Compute hours from exact integer microseconds; no binary float rounding.
    seconds = (Decimal(duration.days * 86400 + duration.seconds)
               + Decimal(duration.microseconds) / Decimal(1_000_000))
    hourly_charge = seconds / Decimal(3600) * HOURLY_FEE
    subtotal = ENTRY_FEE + hourly_charge
    rate = DISCOUNT_RATE if duration > DISCOUNT_THRESHOLD else Decimal("0")
    discount = subtotal * rate
    total = (subtotal - discount).quantize(CENT, rounding=ROUND_HALF_UP)
    return Receipt(vehicle.plate, vehicle.entry, exit_time, duration,
                   hourly_charge, subtotal, rate, discount, total)


class ParkingLot:
    """Unique active plates; remove a vehicle only after a valid exit and save."""
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path is not None else None
        self._active: dict[str, Vehicle] = {}
        if self.path is not None and self.path.exists():
            self._load()

    @property
    def active(self) -> tuple[Vehicle, ...]:
        return tuple(sorted(self._active.values(), key=lambda item: item.entry))

    def _load(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            if data["version"] != 1 or not isinstance(data["vehicles"], list):
                raise ValueError("Unsupported data format")
            plates = {}
            for row in data["vehicles"]:
                plate = normalize_plate(row["plate"])
                entered = datetime.fromisoformat(row["entry"])
                if entered.tzinfo is not None or plate in plates:
                    raise ValueError("Invalid or duplicate record")
                plates[plate] = Vehicle(plate, entered)
            self._active = plates
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise ParkingError(f"Unable to read parking data. Existing file was not overwritten: {exc}") from exc

    def _commit(self, updated: dict[str, Vehicle]):
        """Write a new file before replacing the old one; preserve state on error."""
        if self.path is not None:
            data = {"version": 1, "vehicles": [
                {"plate": v.plate, "entry": v.entry.isoformat()} for v in updated.values()
            ]}
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                                  dir=self.path.parent, prefix=".parking_",
                                                  suffix=".tmp", delete=False) as file:
                    temporary = Path(file.name)
                    json.dump(data, file, ensure_ascii=False, indent=2)
                    file.write("\n")
                os.replace(temporary, self.path)
                temporary = None
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)
        self._active = updated

    def register(self, plate: str, entry_time: datetime) -> Vehicle:
        plate = normalize_plate(plate)
        if entry_time.tzinfo is not None:
            raise ParkingError("Use local date/time without a timezone.")
        if plate in self._active:
            raise ParkingError("This vehicle is already parked.")
        vehicle = Vehicle(plate, entry_time)
        self._commit({**self._active, plate: vehicle})
        return vehicle

    def checkout(self, plate: str, exit_time: datetime) -> Receipt:
        plate = normalize_plate(plate)
        if plate not in self._active:
            raise ParkingError("Vehicle not found in the active parking list.")
        receipt = calculate_fee(self._active[plate], exit_time)
        updated = dict(self._active)
        del updated[plate]
        self._commit(updated)
        return receipt
