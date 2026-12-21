"""Exercise 8.2: how many days old are you, and what weekday were you born on?"""

from datetime import date


def age_report(born: date, today: date) -> str:
    days = (today - born).days
    return f"You are {days:,} days old and were born on a {born:%A}."
