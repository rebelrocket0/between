"""Invented sample data for `python3 server.py --demo`.

Everything here is made up: no real names, courses, calendars, Canvas data, or task lists.
Due dates are relative to today, so the demo stays current whenever it starts.
"""

# Settings used instead of .env in demo mode. Nothing else is read from disk.
DEMO_CONFIG = {"TIMEZONE": "America/New_York"}

# due_in_days: days from today, or None for no deadline.
# box: do_now | plan | quick | someday. area: a slug from AREAS in server.py.
TASKS = [
    {"title": "Submit lab report", "minutes": 45, "due_in_days": 1, "box": "do_now", "area": "school"},
    {"title": "Problem set 4", "minutes": 90, "due_in_days": 3, "box": "plan", "area": "school"},
    {"title": "Read chapter 6", "minutes": 60, "due_in_days": 5, "box": "plan", "area": "school"},
    {"title": "Draft project proposal", "minutes": 120, "due_in_days": 7, "box": "plan", "area": "work"},
    {"title": "Reply to recruiter email", "minutes": 15, "due_in_days": 2, "box": "quick", "area": "work"},
    {"title": "Renew library books", "minutes": 10, "due_in_days": 9, "box": "quick", "area": "home"},
    {"title": "Sketch app onboarding ideas", "minutes": 40, "due_in_days": None, "box": "someday", "area": "hobbies"},
    {"title": "Learn a new keyboard shortcut set", "minutes": 20, "due_in_days": None, "box": "someday", "area": "work"},
]

# Busy times as (day offset from today, start "HH:MM", end "HH:MM"). Shown as plain busy time; no titles.
BUSY = [
    (0, "09:00", "10:15"),
    (0, "13:00", "14:00"),
    (1, "10:00", "11:30"),
    (1, "15:00", "16:00"),
    (2, "09:30", "10:30"),
]
