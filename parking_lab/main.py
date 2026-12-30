"""Terminal parking menu. Run: python main.py"""
from __future__ import annotations

import argparse
from pathlib import Path

from parking import DATA_FILE, ENTRY_FEE, HOURLY_FEE, ParkingError, ParkingLot, duration_text, money, parse_datetime


def show_receipt(receipt):
    print("\n" + "=" * 45 + "\nPARKING RECEIPT")
    print(f"Plate:     {receipt.plate}")
    print(f"Entry:     {receipt.entry:%Y-%m-%d %H:%M:%S}")
    print(f"Exit:      {receipt.exit:%Y-%m-%d %H:%M:%S}")
    print(f"Duration:  {duration_text(receipt.duration)}")
    print(f"Entry fee: {money(ENTRY_FEE)} Toman")
    print(f"Time fee:  {money(receipt.hourly_charge)} Toman")
    print(f"Subtotal:  {money(receipt.subtotal)} Toman")
    print(f"Discount:  {receipt.discount_rate * 100:.0f}% (-{money(receipt.discount)} Toman)")
    print(f"TOTAL:     {money(receipt.total)} Toman")
    print("=" * 45)


def main():
    parser = argparse.ArgumentParser(description="DEV LAB | Parking management")
    parser.add_argument("--data", type=Path, default=DATA_FILE,
                        help="Optional path for the active-vehicle JSON file")
    parser.add_argument("--memory", action="store_true", help="Do not save records between sessions")
    args = parser.parse_args()
    try:
        lot = ParkingLot(None if args.memory else args.data)
    except ParkingError as exc:
        print(f"Error: {exc}")
        return 1
    print("DEV LAB / EXERCISE 06 / PARKING LAB")
    print(f"Rates: {ENTRY_FEE} Toman entry + {HOURLY_FEE} Toman/hour; 20% off if over 8 hours.")
    try:
        while True:
            print("\n1. Register entry\n2. Exit vehicle & calculate fee\n3. List parked vehicles\n0. Quit")
            choice = input("Select option: ").strip()
            try:
                if choice == "1":
                    plate = input("Plate: ")
                    time = parse_datetime(input("Entry date/time (YYYY-MM-DD HH:MM, blank = now): "))
                    vehicle = lot.register(plate, time)
                    print(f"Registered {vehicle.plate} at {vehicle.entry:%Y-%m-%d %H:%M:%S}.")
                elif choice == "2":
                    plate = input("Plate: ")
                    time = parse_datetime(input("Exit date/time (YYYY-MM-DD HH:MM, blank = now): "))
                    show_receipt(lot.checkout(plate, time))
                elif choice == "3":
                    print(f"\nActive vehicles: {len(lot.active)}")
                    for vehicle in lot.active:
                        print(f"{vehicle.plate} | {vehicle.entry:%Y-%m-%d %H:%M:%S}")
                elif choice == "0":
                    return 0
                else:
                    print("Invalid option. Choose 1, 2, 3 or 0.")
            except (ParkingError, OSError) as exc:
                print(f"Error: {exc}")
    except (KeyboardInterrupt, EOFError):
        print("\nParking manager closed.")
        return 0


if __name__ == "__main__":
    raise SystemExit(main())
