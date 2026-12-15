from datetime import date
import inflect
import sys


p = inflect.engine()


def main():
    birth_date = input("Date of Birth: ")
    try:
        year, month, day = map(int, birth_date.split("-"))
        dob = date(year, month, day)
    except ValueError:
        sys.exit("Invalid date")

    minutes = calculate_minutes(dob, date.today())
    print(format_minutes(minutes))


def calculate_minutes(dob, today):
    if dob > today:
        sys.exit("Invalid date")
    delta = today - dob
    return delta.days * 24 * 60


def format_minutes(minutes):
    words = p.number_to_words(minutes, andword="")
    return f"{words.capitalize()} minutes"


if __name__ == "__main__":
    main()
