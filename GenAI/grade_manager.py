"""
Student Grade Manager
Week 1 - Day 2 assignment
"""

students = []  # list of {"name": str, "mark": float}

MIN_MARK = 0
MAX_MARK = 100
MAX_NAME_LENGTH = 20


def get_grade(mark):
    """Return the letter grade for a mark. Boundaries are inclusive."""
    if mark >= 90:
        return "A"
    elif mark >= 80:
        return "B"
    elif mark >= 70:
        return "C"
    elif mark >= 60:
        return "D"
    else:
        return "E"


def format_mark(mark):
    """Show 92 instead of 92.0, but keep 87.5 as 87.5."""
    return str(int(mark)) if mark == int(mark) else f"{mark:.1f}"


def ask(prompt):
    """input() that never crashes on Ctrl+D / Ctrl+C; returns None instead."""
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return None


def ask_name():
    """Keep asking until a valid name is entered. Returns None to cancel."""
    while True:
        name = ask("Student name (or press Enter to cancel): ")
        if name is None or name == "":
            return None
        if len(name) > MAX_NAME_LENGTH:
            print(f"  Name is too long. Use {MAX_NAME_LENGTH} characters or fewer.")
            continue
        if not any(ch.isalpha() for ch in name):
            print("  A name must contain at least one letter.")
            continue
        return name.title()


def ask_mark(name):
    """Keep asking until a mark between 0 and 100 is entered. Returns None to cancel."""
    while True:
        text = ask(f"Mark for {name} ({MIN_MARK}-{MAX_MARK}, or press Enter to cancel): ")
        if text is None or text == "":
            return None
        try:
            mark = float(text)
        except ValueError:
            print(f"  '{text}' is not a number. Please enter a number like 78.")
            continue
        if mark != mark or mark in (float("inf"), float("-inf")):  # nan / inf
            print("  Please enter a real number.")
            continue
        if mark < MIN_MARK or mark > MAX_MARK:
            print(f"  {format_mark(mark)} is out of range. Marks must be {MIN_MARK} to {MAX_MARK}.")
            continue
        return mark


def find_students(name):
    """Return every stored student with this name (case-insensitive)."""
    return [s for s in students if s["name"].lower() == name.lower()]


def add_student():
    """Ask for a name and mark, validate both, and store the student."""
    print("\n--- Add a student ---")
    name = ask_name()
    if name is None:
        print("Cancelled. No student added.")
        return

    existing = find_students(name)
    if existing:
        print(f"  There is already a student called {name} "
              f"(mark {format_mark(existing[0]['mark'])}).")
        choice = ask("  [N]ew student with the same name, [U]pdate existing mark, "
                     "or [C]ancel? ")
        choice = (choice or "c").lower()
        if choice.startswith("u"):
            mark = ask_mark(name)
            if mark is None:
                print("Cancelled. Nothing changed.")
                return
            existing[0]["mark"] = mark
            print(f"Updated {name}: {format_mark(mark)} ({get_grade(mark)})")
            return
        elif not choice.startswith("n"):
            print("Cancelled. No student added.")
            return
        # A second student with the same name: number them so the table is clear.
        name = f"{name} ({len(existing) + 1})"

    mark = ask_mark(name)
    if mark is None:
        print("Cancelled. No student added.")
        return

    students.append({"name": name, "mark": mark})
    print(f"Added {name}: {format_mark(mark)} ({get_grade(mark)})")


def show_results():
    """Print an aligned table of name, mark, grade plus average, highest, lowest."""
    print()
    if not students:
        print("No students yet. Choose 1 to add one first.")
        return

    name_width = max(len("Name"), max(len(s["name"]) for s in students)) + 4

    print(f"{'Name':<{name_width}}{'Mark':>6}{'Grade':>9}")
    print("-" * (name_width + 15))
    for s in students:
        print(f"{s['name']:<{name_width}}{format_mark(s['mark']):>6}{get_grade(s['mark']):>8}")
    print("-" * (name_width + 15))

    marks = [s["mark"] for s in students]
    average = sum(marks) / len(marks)
    print(f"Average: {average:.1f}    "
          f"Highest: {format_mark(max(marks))}    "
          f"Lowest: {format_mark(min(marks))}")


def main():
    print("=== Student Grade Manager ===")
    while True:
        print("\n1. Add student")
        print("2. Show results")
        print("3. Quit")
        choice = ask("Choose 1, 2 or 3: ")

        if choice is None or choice == "3" or (choice and choice.lower() in ("q", "quit")):
            print("Goodbye!")
            break
        elif choice == "1":
            add_student()
        elif choice == "2":
            show_results()
        else:
            print(f"'{choice}' is not an option. Please type 1, 2 or 3.")


if __name__ == "__main__":
    main()