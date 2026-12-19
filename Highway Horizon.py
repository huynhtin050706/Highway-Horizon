# Highway Horizon
# Author: Tin Huynh
# Instructor: Professor Dennison
# Date: 12/14/2025

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple

# Data models
@dataclass
class Car:

    # Represents a car in the rental system
    car_id: str
    make: str
    model: str
    daily_rate: float
    available: bool = True              # Tracks if the car is currently available

@dataclass
class Booking:

    # Represents a booking made by a customer
    booking_id: str
    customer_name: str
    car_id: str
    start_day: int           # Simplified as integer (EX: day of month)
    end_day: int
    total_cost: float

# Inventory and bookings store
class Inventory:
    def __init__(self):

        # Dictionary keyed by car_id for fast lookup
        self.cars: Dict[str, Car] = {}

    def add_car(self, car: Car) -> None:

        # Add a car to inventory, ensuring unique ID and valid rate
        if car.car_id in self.cars:
            raise ValueError(f"Car ID '{car.car_id}' already exists.")
        if car.daily_rate <= 0:
            raise ValueError("Daily rate must be positive.")
        self.cars[car.car_id] = car

    def set_availability(self, car_id: str, available: bool) -> None:

        # Update availability of a car
        car = self.cars.get(car_id)
        if not car:
            raise KeyError(f"Car ID '{car_id}' not found.")
        car.available = available

    def get_available_cars(self) -> List[Car]:

        # Return only cars that are currently available
        return [c for c in self.cars.values() if c.available]

    def find_car(self, car_id: str) -> Optional[Car]:

        # Find a car by ID
        return self.cars.get(car_id)

class BookingStore:
    def __init__(self):

        # List to maintain ordered bookings
        self.bookings: List[Booking] = []

    def add_booking (self, booking: Booking) -> None:

        # Add a booking, ensuring unique booking ID
        if any(b.booking_id == booking.booking_id for b in self.bookings):
            raise ValueError(f"Booking ID '{booking.booking_id}' already exists.")
        self.bookings.append(booking)

    def find_by_customer(self, customer_name: str) -> List[Booking]:

        # Find all bookings for a specific customer
        return [b for b in self.bookings if b.customer_name.lower() == customer_name.lower()]

    def list_all(self) -> List[Booking]:
        # Return all bookings
        return list(self.bookings)

    # Validation and calculations
def validate_rental_days(start_day: int, end_day: int) -> Tuple[bool, str]:

    # Ensure rental days are valid (positive, end > start, max 60 days)
    if start_day <= 0 or end_day <= 0:
        return False, "Start and end days must be positive integers."
    if end_day <= start_day:
        return False, "End day must be greater than start day."
    if (end_day - start_day) > 30:
        return False, "Maximum rental length is 30 days due to the need for car checkups, please return your current car, and we can issue you a different rental car if you still need one when the current car has been dropped off. We apologize for this inconvenience and hope that you will understand."
    return True, ""

def calculate_rental_cost(daily_rate: float, start_day: int, end_day: int, tax_rate: float = 0.08) -> float:

    # Calculate rental cost with discount and tax
    try:
        days = end_day - start_day
        if days <= 0:
            raise ValueError("Rental days must be positive.")
        base = daily_rate * days

        # Long-rental discount: 10% off for 7+ days
        discount = 0.10 * base if days >= 7 else 0.0
        subtotal = base - discount
        tax = tax_rate * subtotal
        total = subtotal + tax
        return round(total, 2)
    except (TypeError, ValueError) as e:
        # Defensive programming for numeric issues
        raise ValueError(f"Error calculating cost: {e}")

def can_book_car(inventory: Inventory, car_id: str) -> Tuple[bool, str]:

    # Check if car exists and is available
    car = inventory.find_car(car_id)
    if car is None:
        return False, f"Car ID '{car_id}' does not exist."
    if not car.available:
        return False, f"Car '{car_id}' is not available."
    return True, ""

# Loyalty Program
class LoyaltyProgram:
    def __init__(self):

        # Dictionary to track points per customer
        self.points: Dict[str, int] = {}

    def add_points(self, customer_name: str, amount: int) -> None:

        # Add points for a customer
        self.points[customer_name] = self.points.get(customer_name, 0) + amount

    def get_points(self, customer_name: str) -> int:

        # Get current points balance
        return self.points.get(customer_name, 0)

    def redeem_points(self, customer_name: str, threshold: int = 100) -> bool:

        # Redeem points for a discount if threshold met (100 points will get 1 free rental day)
        if self.get_points(customer_name) >= threshold:
            self.points[customer_name] -= threshold
            return True
        return False

# Core workflow functions
def create_booking(
    booking_store: BookingStore,
    inventory: Inventory,
    booking_id: str,
    customer_name: str,
    car_id: str,
    start_day: int,
    end_day: int,
    loyalty: LoyaltyProgram,
) -> Booking:

    # Validate car availability
    ok, msg = can_book_car(inventory, car_id)
    if not ok:
        raise ValueError(msg)

    # Validate rental days
    ok, msg = validate_rental_days(start_day, end_day)
    if not ok:
        raise ValueError(msg)

    car = inventory.find_car(car_id)
    if car is None:
        raise KeyError(f"Car ID '{car_id}' not found during booking.")

    # Calculate base cost
    total_cost = calculate_rental_cost(car.daily_rate, start_day, end_day)

    # Loyalty points logic: customers will earn 10 points per day
    days = end_day - start_day
    earned_points = days * 10
    loyalty.add_points(customer_name, earned_points)
    print(f"\n{customer_name} earned {earned_points} loyalty points!")

    # Redeem points if eligible
    if loyalty.redeem_points(customer_name):
        print(f"{customer_name} redeemed 100 points for a free rental day!")
        total_cost -= car.daily_rate
        total_cost = max(total_cost, 0)

    # Create booking object
    booking = Booking(
        booking_id=booking_id,
        customer_name=customer_name.strip(),
        car_id=car_id,
        start_day=start_day,
        end_day=end_day,
        total_cost=total_cost,
    )
    booking_store.add_booking(booking)
    inventory.set_availability(car_id, False)        # mark car as rented
    return booking

def end_booking(booking_store: BookingStore, inventory: Inventory, booking_id: str) -> None:

    # Mark car available again after return
    found_idx = -1
    car_id = None
    for i, b in enumerate(booking_store.bookings):
        if b.booking_id == booking_id:
            found_idx = i
            car_id = b.car_id
            break

    # Booking ID is not found
    if found_idx == -1:
        raise KeyError(f"Booking '{booking_id}' not found.")

    # Remove booking and free car
    booking_store.bookings.pop(found_idx)
    if car_id:
        inventory.set_availability(car_id, True)

# Simple CLI loop (demo)
def demo_cli() -> None:
    inventory = Inventory()
    store = BookingStore()
    loyalty = LoyaltyProgram()

    # Cars currently in inventory
    inventory.add_car(Car("c001", "Toyota", "Corolla", daily_rate=39.99))
    inventory.add_car(Car("c002", "Honda", "Civic", daily_rate=42.50))
    inventory.add_car(Car("c003", "Tesla", "Model 3", daily_rate=129.00))

    # Welcome and guarantee message
    print("\033[1mWelcome to Highway Horizon!\033[0m")
    print("\033[1mOur company value customers' trust and can guarantee that there will be no hidden fees in your booking!\033[0m")
    print("Please type \033[1;4m'help'\033[0m to begin the booking process, or type \033[1;4m'quit'\033[0m to exit.")

    while True:
        cmd = input("> ").strip().lower()

        # Loop termination condition
        if cmd in ("quit", "exit"):
            print("Thank You For Using Highway Horizon, See You Next Time!")
            break

        if cmd == "help":

            # Show available commands
            print("Please choose and type in one of the underlined word:")
            print("- \033[1;4mlist\033[0m: show available cars")
            print("- \033[1;4mbook\033[0m: create a booking")
            print("- \033[1;4mmy\033[0m: list my bookings")
            print("- \033[1;4mend\033[0m: end a booking by id")
            print("- \033[1;4mall\033[0m: list all bookings")
            print("- \033[1;4mpoints\033[0m: view loyalty points")
            continue

        try:

            if cmd == "list":
                cars = inventory.get_available_cars()
                if not cars:
                    print("No cars available.")
                else:
                    tax_rate = 0.08
                    for c in cars:

                        # Calculate daily rate including tax
                        rate_with_tax = round(c.daily_rate * (1 + tax_rate), 2)
                        print(f"{c.car_id}: {c.make} {c.model} - ${rate_with_tax:.2f}/day (tax and fees included)")

                    # Add discount message after listing
                    print("\033[1;4mSpecial Offer\033[0m: Rentals of 7 days or more will receive a 10% discount!")

            elif cmd == "book":
                print("Type 'help' if you need to see command list again")
                customer = input("Customer name: ").strip()
                car_id = input("Car ID: ").strip()

                # Validate that start and end days are integers
                try:
                    start = int(input("Start day (1-31): ").strip())
                    end = int(input("End day (1-31): ").strip())
                except ValueError:
                    print("Start and End days must be integers.")
                    continue

                # Generate booking ID automatically
                booking_id = f"B{len(store.bookings)+1:03d}"

                # Create booking and apply loyalty program
                booking = create_booking(store, inventory, booking_id, customer, car_id, start, end, loyalty)
                print(f"Booked {booking.car_id} for {booking.customer_name}. Total: ${booking.total_cost:.2f}. Booking ID: {booking.booking_id}")

            # Command: View bookings for a specific customer
            elif cmd == "my":
                print("Type 'help' if you need to see command list again")
                customer = input("Customer name: ").strip()
                bookings = store.find_by_customer(customer)
                if not bookings:
                    print("No bookings found.")
                else:
                    for b in bookings:
                        print(f"    Booking ID: {b.booking_id}")
                        print(f"    Car ID: {b.car_id}")
                        print(f"    (Start Date - End Day): {b.start_day} - {b.end_day}")
                        print(f"    Total: ${b.total_cost:.2f}")

            # Command: end a booking and free up the car
            elif cmd == "end":
                print("Type 'help' if you need to see command list again")
                bid = input("Booking ID: ").strip()
                end_booking(store, inventory, bid)
                print(f"Booking {bid} ended. Car is now available.")

            # Command: check loyalty points balance
            elif cmd == "points":
                print("Type 'help' if you need to see command list again")
                customer = input("Customer name: ").strip()
                pts = loyalty.get_points(customer)
                print(f"{customer} has {pts} loyalty points.")

            # Command: List all bookings in the system
            elif cmd == "all":
                print("Type 'help' if you need to see command list again")
                for b in store.list_all():
                    print(f"{b.booking_id}: {b.customer_name} -> {b.car_id} ({b.start_day}-{b.end_day}) ${b.total_cost:.2f}")

            else:
                print("Unknown command. Type 'help' for options.")

        # Centralized error handling for predictable user feedback
        except (ValueError, KeyError) as e:
            # Centralized error handling for predictable user feedback
            print(f"Error: {e}")

# Entry point for the program
if __name__ == "__main__":
    demo_cli()

