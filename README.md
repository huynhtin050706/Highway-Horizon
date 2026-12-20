# Highway Horizon

Command-line Python car-rental application managing vehicle inventory, bookings, pricing/tax calculations, and a points-based loyalty program.

## Key Features
- **Inventory Management:** Tracks car availability (`c001`–`c003` seeded in the demo) and prevents duplicate IDs or non-positive rates.
- **Booking & Pricing Logic:** Handles reservations, returns/check-ins, 8% tax, and a 10% discount on rentals of 7+ days.
- **Loyalty Program:** Awards 10 points per rental day and allows redeeming 100 points toward a free rental day.
- **Validation & Error Handling:** Enforces positive integer day ranges (up to 30 days), checks car availability, and catches invalid CLI inputs.

## Tech Stack
- **Language:** Python 3.7+ (standard library only: `dataclasses`, `typing`)
- **Interface:** Interactive CLI (uses ANSI escape codes for formatting)

## How to Run
```bash
python highway_horizon.py
