import csv

class RoomNotFoundError(Exception):
    pass

class TimeslotAlreadyBookedError(Exception):
    pass

class RoomAlreadyExistsError(Exception):
    pass

class Room:
    def __init__(self, room_no, building, capacity, booked_hours=None):
        self.room_no = room_no
        self.building = building
        self.capacity = capacity
        self.booked_hours = booked_hours if booked_hours is not None else []

    def is_available(self, hour):
        return hour not in self.booked_hours

    def book_hour(self, hour):
        if not 0 <= hour <= 23:
            raise ValueError("Hour must be between 0 and 23.")
            
        if not self.is_available(hour):
            raise TimeslotAlreadyBookedError(
                f"Hour {hour} is already booked for room {self.room_no}."
            )
        
        self.booked_hours.append(hour)

    def to_csv_row(self):
        sorted_hours = sorted(self.booked_hours)
        booked_hours_str = ";".join(map(str, sorted_hours))
        
        return [str(self.room_no), self.building, str(self.capacity), booked_hours_str]

    def __str__(self):
        details = (
            f"--- Room Details ---\n"
            f"Room No:   {self.room_no}\n"
            f"Building:  {self.building}\n"
            f"Capacity:  {self.capacity}\n"
            f"Schedule (Booked Hours):"
        )
        
        if not self.booked_hours:
            schedule = " All hours are free."
        else:
            sorted_hours = sorted(self.booked_hours)
            schedule = f" {', '.join(map(str, sorted_hours))}"
            
        return details + schedule

class BookingSystem:
    def __init__(self, csv_file):
        self.rooms = {}
        self.csv_file = csv_file
        self.load_from_csv()

    def load_from_csv(self):
        print(f"System loading data from '{self.csv_file}'...")
        try:
            with open(self.csv_file, mode='r', newline='', encoding='utf-8') as file:
                reader = csv.reader(file)
                
                try:
                    header = next(reader)
                    if header != ['room_no', 'building', 'capacity', 'booked_hours']:
                         print(f"Warning: CSV file has unexpected headers: {header}")
                except StopIteration:
                    print("CSV file is empty. No data to load.")
                    return

                count = 0
                for row in reader:
                    if not row: continue
                    
                    try:
                        room_no = int(row[0])
                        building = row[1]
                        capacity = int(row[2])
                        booked_hours_str = row[3]
                        
                        booked_hours = []
                        if booked_hours_str:
                            for h in booked_hours_str.split(';'):
                                booked_hours.append(int(h))
                        
                        self.rooms[room_no] = Room(room_no, building, capacity, booked_hours)
                        count += 1
                    except (ValueError, IndexError) as e:
                        print(f"Warning: Skipping malformed row in CSV: {row}. Error: {e}")

            print(f"Loaded {count} rooms successfully.")

        except FileNotFoundError:
            print(f"'{self.csv_file}' not found. Starting with an empty system.")
        except Exception as e:
            print(f"An unexpected error occurred while loading CSV: {e}")

    def save_to_csv(self):
        print(f"\nSaving data to '{self.csv_file}'...")
        try:
            with open(self.csv_file, mode='w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                
                writer.writerow(['room_no', 'building', 'capacity', 'booked_hours'])
                
                for room in self.rooms.values():
                    writer.writerow(room.to_csv_row())
            
            print("Data saved successfully.")
        except IOError as e:
            print(f"Error: Could not save data to file. {e}")
        except Exception as e:
            print(f"An unexpected error occurred while saving CSV: {e}")

    def create_room(self, room_no, building, capacity):
        if room_no in self.rooms:
            raise RoomAlreadyExistsError(f"Room with ID '{room_no}' already exists.")
        
        new_room = Room(room_no, building, capacity)
        self.rooms[room_no] = new_room
        print(f"Success: Room '{room_no}' created in {building} with capacity {capacity}.")

    def book_room(self, room_no, hour):
        if room_no not in self.rooms:
            raise RoomNotFoundError(f"Room with ID '{room_no}' not found.")
            
        room = self.rooms[room_no]
        
        room.book_hour(hour)
        print(f"Success: Room '{room_no}' has been booked for hour {hour}.")

    def view_room_schedule(self, room_no):
        if room_no not in self.rooms:
            raise RoomNotFoundError(f"Room with ID '{room_no}' not found.")
        
        return self.rooms[room_no]

    def find_rooms(self, building=None, min_capacity=None, free_at_hour=None):
        filtered_rooms = list(self.rooms.values())
        
        if building:
            filtered_rooms = [
                r for r in filtered_rooms if r.building.lower() == building.lower()
            ]
        
        if min_capacity is not None:
            filtered_rooms = [
                r for r in filtered_rooms if r.capacity >= min_capacity
            ]
            
        if free_at_hour is not None:
            if not 0 <= free_at_hour <= 23:
                raise ValueError("Hour must be between 0 and 23.")
            filtered_rooms = [
                r for r in filtered_rooms if r.is_available(free_at_hour)
            ]
            
        return filtered_rooms

def get_input(prompt, type_converter=str, allow_empty=False):
    while True:
        try:
            val = input(prompt).strip()
            if not val and not allow_empty:
                print("Error: Input cannot be empty.")
                continue
            if not val and allow_empty:
                return None
            return type_converter(val)
        except ValueError:
            print(f"Error: Invalid input. Please enter a valid {type_converter.__name__}.")
        except Exception as e:
            print(f"An error occurred: {e}")

def main():
    csv_file_name = "bookings_final_state.csv"
    system = BookingSystem(csv_file_name)

    print("\n--- Welcome to the Classroom Booking System ---")

    while True:
        print("\nWhat would you like to do?")
        print("  1. Create a new room")
        print("  2. Book a room")
        print("  3. View a room's schedule")
        print("  4. Find available rooms")
        print("  5. Exit")
        
        choice = input("Enter your choice (1-5): ").strip()

        try:
            if choice == '1':
                print("\n--- Create a New Room ---")
                room_no = get_input("Enter Room No. (e.g., 6101): ", int)
                building = get_input("Enter Building Name (e.g., 'NAB'): ")
                capacity = get_input("Enter Capacity (e.g., 50): ", int)
                system.create_room(room_no, building, capacity)

            elif choice == '2':
                print("\n--- Book a Room ---")
                room_no = get_input("Enter Room No. to book: ", int)
                hour = get_input("Enter hour to book (0-23): ", int)
                system.book_room(room_no, hour)

            elif choice == '3':
                print("\n--- View Room's Schedule ---")
                room_no = get_input("Enter Room No. to view: ", int)
                room = system.view_room_schedule(room_no)
                print(room)

            elif choice == '4':
                print("\n--- Find Rooms (press Enter to skip a filter) ---")
                building = get_input("Filter by building: ", allow_empty=True)
                capacity_str = get_input("Filter by minimum capacity: ", allow_empty=True)
                hour_str = get_input("Filter by hour available (0-23): ", allow_empty=True)
                
                min_capacity = int(capacity_str) if capacity_str else None
                free_at_hour = int(hour_str) if hour_str else None
                
                results = system.find_rooms(building, min_capacity, free_at_hour)
                
                if not results:
                    print("\nNo rooms found matching all criteria.")
                else:
                    print(f"\nFound {len(results)} matching room(s):")
                    for room in results:
                        print(f"  - {room.room_no} ({room.building}, Cap: {room.capacity})")

            elif choice == '5':
                system.save_to_csv()
                print("Goodbye!")
                break

            else:
                print("Error: Invalid choice. Please enter a number from 1 to 5.")

        except (RoomNotFoundError, TimeslotAlreadyBookedError, RoomAlreadyExistsError) as e:
            print(f"\nOperation failed. Error: {e}")
        except ValueError as e:
            print(f"\nInvalid input. Error: {e}")
        except Exception as e:
            print(f"\nAn unexpected error occurred: {e}")

if __name__ == "__main__":
    main()
