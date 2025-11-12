# Smart Classroom and Timetable Scheduler (no external libraries)
# Works out-of-the-box with standard Python 3.x

import random
from collections import defaultdict, namedtuple

# ---------- Data Models ----------
Classroom = namedtuple("Classroom", ["room_no", "capacity"])
Course = namedtuple("Course", ["name", "faculty", "duration"])  # duration = hours per week

# ---------- Example Data (you can edit these) ----------
classrooms = [
    Classroom("Room A", 40),
    Classroom("Room B", 50),
    Classroom("Room C", 30),
]

courses = [
    Course("Math", "Prof. Rao", 3),
    Course("Physics", "Dr. Mehta", 3),
    Course("Chemistry", "Dr. Sen", 2),
    Course("Computer Science", "Prof. Gupta", 3),
    Course("English", "Ms. Sharma", 2),
]

days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
times = ["9-10", "10-11", "11-12", "1-2", "2-3", "3-4"]

# ---------- Timetable Generator ----------
def generate_timetable(courses, classrooms, days, times, seed=None):
    """
    Greedy scheduler:
      - Builds a list of all slots (day, time).
      - For each course, finds free slots (no faculty or room conflict) and assigns required number of slots.
    Returns:
      - schedule: dict mapping (day, time) -> (course_name, faculty, room_no)
      - success: True if all courses got required hours, False otherwise
      - message: info on failure if any
    """
    if seed is not None:
        random.seed(seed)

    all_slots = [(d, t) for d in days for t in times]
    random.shuffle(all_slots)  # randomize assignment order

    # trackers
    schedule = {}  # (day, time) -> (course_name, faculty, room_no)
    faculty_busy = set()  # (faculty, day, time)
    room_busy = set()     # (room_no, day, time)

    # We'll iterate courses in order (you can change ordering for fairness)
    for course in courses:
        needed = course.duration
        assigned = 0

        # Try all available slots in shuffled order each time
        for slot in list(all_slots):  # list() so we can modify all_slots inside loop
            if assigned >= needed:
                break

            day, time = slot

            # find a classroom that's free at this slot
            chosen_room = None
            for room in classrooms:
                if (room.room_no, day, time) not in room_busy:
                    # if faculty also free
                    if (course.faculty, day, time) not in faculty_busy:
                        chosen_room = room
                        break

            if chosen_room is None:
                continue  # no room/faculty free in this slot

            # assign
            schedule[(day, time)] = (course.name, course.faculty, chosen_room.room_no)
            faculty_busy.add((course.faculty, day, time))
            room_busy.add((chosen_room.room_no, day, time))
            assigned += 1

            # remove this slot from future consideration
            try:
                all_slots.remove(slot)
            except ValueError:
                pass

        if assigned < needed:
            # couldn't allocate all required hours for this course
            message = (f"NOT ENOUGH SLOTS: Could only assign {assigned}/{needed} "
                       f"hours for course '{course.name}' taught by {course.faculty}.")
            return schedule, False, message

    return schedule, True, "All courses scheduled successfully."

# ---------- Display Function ----------
def display_timetable(schedule, days, times):
    header = f"{'Day':<10} | {'Time':<6} | {'Course':<20} | {'Faculty':<15} | {'Room':<6}"
    sep = "-" * len(header)
    print("\nSMART CLASSROOM TIMETABLE\n")
    print(header)
    print(sep)

    # Print rows sorted by day index and time index
    for day in days:
        for time in times:
            key = (day, time)
            if key in schedule:
                course, faculty, room = schedule[key]
                print(f"{day:<10} | {time:<6} | {course:<20} | {faculty:<15} | {room:<6}")
            else:
                print(f"{day:<10} | {time:<6} | {'---':<20} | {'---':<15} | {'---':<6}")
    print(sep)

# ---------- Main ----------
if __name__ == "__main__":
    sched, ok, msg = generate_timetable(courses, classrooms, days, times, seed=42)
    if not ok:
        print("ERROR:", msg)
    display_timetable(sched, days, times)
