# Required libraries
import csv                  # For reading CSV files
from datetime import datetime, timedelta    # For date operations
import os                  # For system operations like clearing screen
import re                  # For regular expressions to parse dates
import sys                # For system operations

# Constants for date formatting
DATE_FORMAT = '%d.%m.%Y'  # Format for displaying dates (DD.MM.YYYY)
CSV_DATE_FORMAT = '%Y-%m-%d'  # Format of dates in the CSV file (YYYY-MM-DD)

class ExamScheduler:
    """
    A class to manage and search through exam schedules.
    
    This class provides functionality to:
    1. Load exam data from a CSV file
    2. Search for exams by course code
    3. Search for exams by proctor name
    4. Search for exams by date
    5. Display upcoming exams
    
    The CSV file should have the following format:
    "Course Exam","Date(YYYY-MM-DD)","Time","Classrooms","Proctors"
    Example:
    "CNG 409 (Quiz 1)","2025-10-23 Thursday","16:40-17:30","S-123","SAMEH F. S. ALGHARABLI,"
    """
    
    def __init__(self, csv_file):
        """
        Initialize the ExamScheduler with a CSV file containing exam data.
        
        Args:
            csv_file (str): Path to the CSV file containing exam schedule.
                           The file should be in CSV format with specific columns.
        
        The initializer:
        1. Stores the CSV file path
        2. Calls load_exams to parse the file
        3. Stores the exam data in self.exams for future searches
        """
        print(f"\nInitializing ExamScheduler with file: {csv_file}")
        self.csv_file = csv_file  # Store the file path
        self.exams = self.load_exams(csv_file)  # Load and parse the exam data
        print(f"Loaded {len(self.exams)} exams from file")

    def load_exams(self, csv_file):
        """
        Load exam data from the CSV file into memory.
        Example line:
        "Course Exam","Date(YYYY-MM-DD)","Time","Classrooms","Proctors"
        
        Args:
            csv_file (str): Path to the CSV file
            
        Returns:
            list: List of dictionaries containing exam information
        """
        exams = []
        try:
            print(f"Attempting to load exam data from: {csv_file}")
            with open(csv_file, 'r', encoding='utf-8') as file:
                # Create CSV reader with custom settings
                reader = csv.reader(file)
                try:
                    # Skip header line
                    header = next(reader)
                    print(f"Found header: {header}")
                except StopIteration:
                    print("❌ Error: CSV file is empty!")
                    return []
                    
                for row in reader:
                    if len(row) < 5:  # Skip incomplete rows
                        continue
                    
                    # Clean up the parts and handle the actual CSV format
                    course_info = row[0].strip()  # e.g., "CNG 409 (Quiz 1)"
                    date_info = row[1].strip()    # e.g., "2025-10-23 Thursday"
                    time = row[2].strip()         # e.g., "16:40-17:30"
                    classrooms = row[3].strip()   # e.g., "S-123"
                    proctors = row[4].strip()     # List of proctors
                    
                    # Extract course code and exam type
                    course_match = re.match(r"([A-Z]+ \d+)\s*\((.*?)\)", course_info)
                    if course_match:
                        course_code = course_match.group(1)
                        exam_type = course_match.group(2)
                    else:
                        course_code = course_info
                        exam_type = ""
                    
                    # Process date (convert from YYYY-MM-DD to DD.MM.YYYY)
                    date_str = date_info.split()[0]  # Get just the date part
                    try:
                        print(f"Processing date: {date_str}")
                        date_obj = datetime.strptime(date_str, '%Y-%m-%d')
                        formatted_date = date_obj.strftime('%d.%m.%Y')
                        print(f"Formatted date: {formatted_date}")
                    except ValueError as e:
                        print(f"Error processing date {date_str}: {e}")
                        continue
                    
                    # Process proctors - split by commas and clean up
                    proctor_list = [p.strip() for p in proctors.split(',') if p.strip()]
                    
                    exam = {
                        'Course': course_code,
                        'ExamType': exam_type,
                        'Date': formatted_date,
                        'Time': time,
                        'Classroom': classrooms,
                        'Proctor': proctor_list  # Now a list of proctors
                    }
                    exams.append(exam)
            return exams
        except Exception as e:
            print(f"Error loading exams: {str(e)}")
            return []
        except FileNotFoundError:
            print("❌ Error: Exam schedule file not found!")
            return []
        except Exception as e:
            print(f"❌ Error reading exam schedule: {str(e)}")
            return []

    def search_by_course(self, course_code):
        """Search for exams by course code"""
        course_code = re.sub(r'\s+', ' ', course_code.strip().upper())
        found = False
        
        # First try exact match
        for exam in self.exams:
            exam_course = re.sub(r'\s+', ' ', exam['Course'].strip().upper())
            if course_code == exam_course:
                self.display_exam(exam)
                found = True
        
        # If no exact match found, try partial match
        if not found:
            for exam in self.exams:
                exam_course = re.sub(r'\s+', ' ', exam['Course'].strip().upper())
                # Split into parts and check if all parts of search term are in the course code
                search_parts = course_code.split()
                if all(part in exam_course for part in search_parts):
                    self.display_exam(exam)
                    found = True
        
        if not found:
            print("\n❌ No exams found for course:", course_code)
            print("💡 Example format: MAT 120 or CNG 105")
            print("💡 Make sure to enter the exact course code.")

    def get_similarity(self, name1, name2):
        """
        Calculate similarity score between two names using character matching.
        Used for finding similar proctor names when exact match isn't found.
        
        Args:
            name1 (str): First name to compare
            name2 (str): Second name to compare
            
        Returns:
            float: Similarity score between 0 and 1 (1 being exact match)
        
        Examples:
            >>> scheduler.get_similarity("John Smith", "Jon Smith")
            0.89  # High similarity due to most characters matching
            >>> scheduler.get_similarity("John Smith", "Jane Doe")
            0.22  # Low similarity due to few matching characters
        
        The algorithm:
        1. Converts both names to lowercase for case-insensitive comparison
        2. Counts matching characters between the names
        3. Normalizes the score by dividing by the length of the longer name
        """
        # Clean and split names into words
        words1 = set(re.sub(r'[^\w\s]', '', name1.lower()).split())
        words2 = set(re.sub(r'[^\w\s]', '', name2.lower()).split())
        
        if not words1 or not words2:
            return 0
        
        # Calculate Jaccard similarity (intersection over union)
        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        
        return intersection / union if union > 0 else 0

    def search_by_proctor(self, proctor_name):
        """
        Search for exams by proctor name and suggest similar names if not found.
        
        Args:
            proctor_name (str): Name of the proctor to search for
        """
        found = False
        all_proctors = set()  # Use set to store unique proctor names
        similar_proctors = [] # Store similar names for suggestions
        search_name = re.sub(r'\s+', ' ', proctor_name.strip().lower())

        # Collect all unique proctor names and search for matches
        for exam in self.exams:
            # Add all proctors from this exam to the set of all proctors
            for proctor in exam['Proctor']:
                proctor_clean = re.sub(r'\s+', ' ', proctor.strip())
                all_proctors.add(proctor_clean)
                # Check if the search term matches this proctor
                if search_name in proctor_clean.lower():
                    self.display_exam(exam)
                    found = True

        if not found:
            # Find similar names from all collected proctors
            for proctor in all_proctors:
                similarity = self.get_similarity(search_name, proctor.lower())
                if similarity > 0.5:  # Increased threshold for better matches
                    similar_proctors.append((similarity, proctor))

            print("\n❌ Proctor not found!")
            if similar_proctors:
                print("\n💡 Did you mean one of these proctors?")
                # Show top 3 most similar names, sorted by similarity
                for _, name in sorted(similar_proctors, reverse=True)[:3]:
                    print(f"   • {name}")
            else:
                print("💡 Make sure to enter the name correctly.")

    def search_by_date(self, date):
        """
        Search for exams on a specific date.
        
        Args:
            date (str): Date to search for in DD.MM.YYYY format
            
        This method:
        1. Validates the date format
        2. Searches for exams on the specified date
        3. If no exams are found, suggests the next available exam date
        4. Handles invalid date formats with helpful error messages
        """
        try:
            # Validate and normalize date format
            date_obj = datetime.strptime(date.strip(), '%d.%m.%Y')
            search_date = date_obj.strftime('%d.%m.%Y')
            
            # Track if we found any matches
            found = False
            
            # Search for exams on the specified date
            for exam in self.exams:
                if exam['Date'] == search_date:
                    self.display_exam(exam)
                    found = True
            
            # If no exams found on the specified date
            if not found:
                print(f"\n❌ No exams scheduled for: {search_date}")
                # Find the next exam after this date
                next_exams = []
                for exam in self.exams:
                    exam_date = datetime.strptime(exam['Date'], '%d.%m.%Y')
                    if exam_date > date_obj:
                        next_exams.append((exam_date, exam))
                
                # If there are future exams, show the next one
                if next_exams:
                    next_exam = min(next_exams, key=lambda x: x[0])
                    print(f"\n💡 The next exam is on {next_exam[1]['Date']}:")
                    self.display_exam(next_exam[1])
                else:
                    print("💡 Try another date or use option 4 to see all upcoming exams.")
        
        except ValueError:
            print("\n❌ Error: Invalid date format!")
            print("💡 Please use DD.MM.YYYY format (e.g., 23.11.2025)")

    def display_exam(self, exam):
        """
        Display exam information in a formatted way.
        
        Args:
            exam (dict): Dictionary containing exam information with keys:
                - Course: Course code
                - ExamType: Type of exam (Quiz, Midterm, etc.)
                - Date: Exam date
                - Time: Exam time
                - Classroom: Location
                - Proctor: List of proctors
        """
        print("\n" + "─" * 60)
        print(f"📚 Course: {exam['Course']}")
        print(f"📝 Exam Type: {exam['ExamType']}")
        print(f"📅 Date: {exam['Date']}")
        print(f"⏰ Time: {exam['Time']}")
        print(f"🏫 Location: {exam['Classroom']}")
        print(f"👨‍🏫 Proctor(s): {', '.join(exam['Proctor']) if exam['Proctor'] else 'No proctor assigned'}")
        print("─" * 60)

    def display_upcoming_exams(self, start_date=None):
        """
        Display all upcoming exams from a specific date.
        If no date is provided, shows exams from today onwards.
        
        Args:
            start_date (str, optional): Date to start showing exams from (DD.MM.YYYY format)
        """
        # Determine the starting date for showing exams
        if start_date is None:
            # If no date provided, use today
            check_date = datetime.now().date()
            print("\n📅 Checking upcoming exams from today...")
        else:
            try:
                # Convert provided date string to date object
                check_date = datetime.strptime(start_date.strip(), '%d.%m.%Y').date()
                print(f"\n📅 Checking upcoming exams from {start_date}...")
            except ValueError:
                # Handle invalid date format
                print("❌ Error: Invalid date format!")
                print("💡 Please use DD.MM.YYYY format (e.g., 23.11.2025)")
                return

        upcoming = []
        for exam in self.exams:
            try:
                # Convert date string to datetime object
                exam_date = datetime.strptime(exam['Date'].strip(), '%d.%m.%Y').date()
                if exam_date >= check_date:
                    upcoming.append((exam_date, exam))
            except ValueError as e:
                print(f"Warning: Could not parse date for {exam['Course']}: {exam['Date']}")
                continue
        
        if upcoming:
            # Sort by date
            upcoming.sort(key=lambda x: x[0])
            
            # Group exams by date and time slot
            current_date = None
            morning_exams = []  # Before 12:00
            afternoon_exams = []  # 12:00 - 16:59
            evening_exams = []  # 17:00 onwards
            
            print("\n📋 UPCOMING EXAMS SCHEDULE")
            print("=" * 80)
            
            for date, exam in upcoming:
                if date != current_date:
                    # Print previous date's exams if any
                    if current_date is not None:
                        self._print_daily_schedule(morning_exams, afternoon_exams, evening_exams)
                        morning_exams = []
                        afternoon_exams = []
                        evening_exams = []
                    
                    # Print new date header
                    print(f"\n{'═' * 80}")
                    print(f"📆 {date.strftime('%A, %d %B %Y')} ", end="")
                    
                    # Calculate days until exam
                    today = datetime.now().date()
                    days_until = (date - today).days
                    if days_until == 0:
                        print("(Today)")
                    elif days_until == 1:
                        print("(Tomorrow)")
                    else:
                        print(f"(in {days_until} days)")
                    print('═' * 80)
                    
                    current_date = date
                
                # Categorize exam by time slot
                time_start = exam['Time'].split('-')[0]
                hour = int(time_start.split(':')[0])
                
                exam_info = {
                    'course': exam['Course'],
                    'type': exam['ExamType'],
                    'time': exam['Time'],
                    'room': exam['Classroom'],
                    'proctors': exam['Proctor']
                }
                
                if hour < 12:
                    morning_exams.append(exam_info)
                elif hour < 17:
                    afternoon_exams.append(exam_info)
                else:
                    evening_exams.append(exam_info)
            
            # Print last date's exams
            if current_date is not None:
                self._print_daily_schedule(morning_exams, afternoon_exams, evening_exams)
                
        else:
            print("\n❌ No upcoming exams found!")
            print("💡 All scheduled exams have passed.")
    
    def _print_daily_schedule(self, morning_exams, afternoon_exams, evening_exams):
        """Helper method to print a day's exam schedule by time slots."""
        if morning_exams:
            print("\n🌅 Morning Exams (Before 12:00)")
            print("-" * 40)
            for exam in sorted(morning_exams, key=lambda x: x['time']):
                self._print_exam_slot(exam)
        
        if afternoon_exams:
            print("\n☀️ Afternoon Exams (12:00 - 16:59)")
            print("-" * 40)
            for exam in sorted(afternoon_exams, key=lambda x: x['time']):
                self._print_exam_slot(exam)
        
        if evening_exams:
            print("\n🌙 Evening Exams (17:00 onwards)")
            print("-" * 40)
            for exam in sorted(evening_exams, key=lambda x: x['time']):
                self._print_exam_slot(exam)
    
    def _print_exam_slot(self, exam):
        """Helper method to print a single exam slot with consistent formatting."""
        print(f"\n⏰ {exam['time']}")
        print(f"📚 Course: {exam['course']} - {exam['type']}")
        print(f"🏫 Room: {exam['room']}")
        if exam['proctors']:
            print(f"👨‍🏫 Proctors: {', '.join(exam['proctors'])}")
        else:
            print("👨‍🏫 Proctors: Not assigned yet")

def clear_screen():
    """Clear the terminal screen."""
    os.system('cls' if os.name == 'nt' else 'clear')

def safe_input(prompt=""):
    """Safely get user input, handling keyboard interrupts."""
    try:
        print(prompt, end='', flush=True)
        return input().strip()
    except KeyboardInterrupt:
        print("\nProgram interrupted by user. Exiting...")
        sys.exit(0)
    except Exception as e:
        print(f"\nError reading input: {str(e)}")
        return ""

def test_upcoming_exams():
    """Test the improved upcoming exams display"""
    try:
        print("\nStarting test mode...")
        csv_file = r"c:\Users\Tuna\OneDrive\Desktop\Midterm Exam Schedule (1).csv"
        print(f"Loading exam schedule from: {csv_file}")
        scheduler = ExamScheduler(csv_file)
        print("Scheduler initialized, displaying upcoming exams:")
        scheduler.display_upcoming_exams()
    except Exception as e:
        print(f"Error in test mode: {str(e)}")

def main():
    """
    Main entry point that handles the exam schedule system.
    
    This function:
    1. Initializes the ExamScheduler with the CSV file
    2. Displays an interactive menu
    3. Handles user input and program flow
    4. Manages error handling and graceful exits
    
    Menu options:
    1. Search by Course Code - Find exams for a specific course
    2. Search by Proctor Name - Find exams supervised by a specific proctor
    3. Search by Date - Find exams on a specific date
    4. Show Upcoming Exams from Today - List all future exams
    5. Show Upcoming Exams from Specific Date - List exams after a given date
    6. Exit - Close the program
    """
    try:
        # Path to the CSV file containing exam schedule
        script_dir = os.path.dirname(os.path.abspath(__file__))
        csv_file = os.path.join(os.path.dirname(script_dir), "Midterm Exam Schedule (1).csv")
        print(f"\nLooking for exam schedule file at: {csv_file}")
        
        if not os.path.exists(csv_file):
            print(f"❌ Error: File not found at {csv_file}")
            print("Please make sure the file exists in the correct location.")
            return
            
        scheduler = ExamScheduler(csv_file)
        if not scheduler.exams:
            print("❌ Error: No exam data was loaded. Please check the file format and contents.")
            return
            
        clear_screen()
        print(f"✅ Successfully loaded {len(scheduler.exams)} exams")
        
        while True:
            try:
                # Clear screen and display main menu
                print("\nExam Schedule Search System")
                print("1. Search by Course Code")
                print("2. Search by Proctor Name")
                print("3. Search by Date")
                print("4. Show Upcoming Exams from Today")
                print("5. Show Upcoming Exams from Specific Date")
                print("6. Exit")

                choice = safe_input("\nEnter your choice (1-6): ")
                choice = choice.strip() if choice else ""

                if choice == "1":
                    print("\nExample format: MAT 120, CNG 105")
                    course = safe_input("Enter course code: ")
                    if course:
                        scheduler.search_by_course(course.strip())

                elif choice == "2":
                    proctor = safe_input("\nEnter proctor name: ")
                    if proctor:
                        scheduler.search_by_proctor(proctor.strip())

                elif choice == "3":
                    date = safe_input("\nEnter date (DD.MM.YYYY): ")
                    if date:
                        scheduler.search_by_date(date.strip())

                elif choice == "4":
                    scheduler.display_upcoming_exams()

                elif choice == "5":
                    print("\nExample format: 23.11.2025")
                    start_date = safe_input("Enter the date to check exams from: ")
                    if start_date:
                        scheduler.display_upcoming_exams(start_date.strip())

                elif choice == "6":
                    print("\nThank you for using the Exam Schedule Search System!")
                    break

                else:
                    print("\nInvalid choice! Please enter a number between 1 and 6.")

                print("\nPress Enter to continue...")
                safe_input()
                clear_screen()

            except KeyboardInterrupt:
                print("\nProgram interrupted by user. Exiting...")
                sys.exit(0)
            except Exception as e:
                print(f"\nAn error occurred: {str(e)}")
                print("\nPress Enter to continue...")
                safe_input()
                clear_screen()

    except KeyboardInterrupt:
        print("\nProgram interrupted by user. Exiting...")
        sys.exit(0)

def test_functionality():
    """Run tests for the exam scheduler functionality"""
    print("\nRunning test mode...")
    
    try:
        # Initialize scheduler
        script_dir = os.path.dirname(os.path.abspath(__file__))
        csv_file = os.path.join(os.path.dirname(script_dir), "Midterm Exam Schedule (1).csv")
        print(f"\nTesting with file: {csv_file}")
        
        if not os.path.exists(csv_file):
            print(f"❌ Error: File not found at {csv_file}")
            return
            
        scheduler = ExamScheduler(csv_file)
        
        # Test upcoming exams
        print("\nTesting upcoming exams from today:")
        scheduler.display_upcoming_exams()
        
        # Test course search
        print("\nTesting course search for CNG 409:")
        scheduler.search_by_course("CNG 409")
        
        # Test date search
        print("\nTesting date search for 06.11.2025:")
        scheduler.search_by_date("06.11.2025")
        
    except Exception as e:
        print(f"\n❌ Test error: {str(e)}")

def interactive_mode():
    """Run the program in interactive mode with menu"""
    main()

def test_mode():
    """Run the program in test mode showing upcoming exams"""
    test_upcoming_exams()

if __name__ == "__main__":
    main()
