# Django Volunteer Roster

A small Django web app for planning volunteer shifts: add volunteers, create shifts with a capacity, assign people, and export each shift's roster as CSV. The scheduling rules (no double booking, no overfilling) are enforced in the model layer, so they apply in the web UI and in the admin.

> A learning project for my portfolio. All demo data is fictional.

## Problem it solves

Small community groups often plan volunteers in a chat or a spreadsheet. Shifts get overfilled, someone is booked for two overlapping slots, or an inactive person is still on the list. This app keeps one source of truth and refuses invalid assignments.

## Features

- Volunteers with name, email (unique), phone and an active flag
- Shifts with date, start/end time, location and capacity
- Assignment rules, checked in one place (`Assignment.clean()`):
  - the volunteer must be active
  - the shift must not be full
  - the same volunteer cannot be added twice
  - a volunteer cannot hold two overlapping shifts on the same day (back-to-back is fine)
- Upcoming and past shift lists with a "filled / capacity" badge
- Shift page to assign or remove volunteers (only eligible volunteers appear in the drop-down)
- CSV download of a shift's roster
- Django admin for full data management
- `seed_demo` command that creates fictional demo data (safe to run repeatedly)

## Tech stack

Python 3.10+, Django 4.2+ (tested with Django 6.1), SQLite, plain HTML templates, Django's built-in test runner.

## Project structure

~~~
django-volunteer-roster/
├── manage.py
├── requirements.txt
├── config/                 # project settings and urls
├── roster/
│   ├── models.py           # Volunteer, Shift, Assignment (+ rules)
│   ├── forms.py            # AssignmentForm (eligible volunteers only)
│   ├── views.py            # list, detail, remove, volunteers, CSV
│   ├── urls.py
│   ├── admin.py
│   ├── migrations/
│   ├── management/commands/seed_demo.py
│   ├── templates/roster/   # base, shift_list, shift_detail, volunteer_list
│   └── tests/              # model rules and view behaviour
~~~

## Setup

~~~bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo       # optional: fictional demo data
python manage.py createsuperuser # optional: to use /admin/
python manage.py runserver
~~~

Open http://127.0.0.1:8000/ for the shift list and http://127.0.0.1:8000/admin/ for the admin.

## Usage

1. Add volunteers and shifts in the admin (or run <code>seed_demo</code> to get 5 volunteers and 9 shifts over the next three days).
2. Open a shift from the list. The page shows "filled / capacity" and the current roster.
3. Choose a volunteer in the drop-down and press Assign. If a rule is broken, for example the shift is full, the page shows the error and nothing is saved.
4. Use Remove to unassign, or Download CSV to export the roster (columns: shift, date, start, end, volunteer, email, phone).

## Running the tests

~~~bash
python manage.py test
~~~

15 tests cover the shift validation, every assignment rule (including the back-to-back and different-day cases) and the views (listing, assigning, full shift, POST-only removal, CSV).

## Limitations and next steps

- No login for the public pages: anyone who can reach the site can assign or remove people. Add authentication before any real use.
- Times are plain local times for one time zone (Asia/Dhaka by default); no recurring shifts.
- Settings are for development (SQLite, <code>DEBUG</code> on by default). Set <code>DJANGO_SECRET_KEY</code>, <code>DJANGO_DEBUG=0</code> and <code>DJANGO_ALLOWED_HOSTS</code> for anything else.
- Ideas: self-service sign-up links, email reminders, recurring shifts, a calendar view.

## Design notes

### Why the rules live in the model

The assignment rules are in <code>Assignment.clean()</code>, not in the view. The admin, the web form and any future API all call <code>full_clean()</code>, so they cannot disagree about what a valid assignment is.

### Overlap check

Two shifts overlap on the same day when each starts before the other ends:

~~~
other.start < new.end  and  other.end > new.start
~~~

Strict comparisons mean a shift that ends at 12:00 and one that starts at 12:00 are allowed.

### Known gap: concurrency

The capacity check reads the current count and then saves. Two people submitting the last spot at the same moment could both succeed. For a small team this is acceptable. For heavier use, wrap assignment in a transaction and lock the shift row with <code>select_for_update()</code>.

### Why a unique constraint as well

<code>clean()</code> gives friendly messages; <code>UniqueConstraint(volunteer, shift)</code> is the database-level safety net against duplicates.
