"""Create fictional demo volunteers and shifts: python manage.py seed_demo"""
from datetime import time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from roster.models import Shift, Volunteer

VOLUNTEERS = [
    ("Demo Volunteer One", "volunteer1@example.com"),
    ("Demo Volunteer Two", "volunteer2@example.com"),
    ("Demo Volunteer Three", "volunteer3@example.com"),
    ("Demo Volunteer Four", "volunteer4@example.com"),
    ("Demo Volunteer Five", "volunteer5@example.com"),
]

SHIFTS = [
    ("Food packing", time(9, 0), time(12, 0), "Community hall", 3),
    ("Distribution desk", time(11, 0), time(14, 0), "Community hall", 2),
    ("Clean-up crew", time(15, 0), time(17, 0), "Community hall", 4),
]


class Command(BaseCommand):
    help = "Create fictional demo volunteers and shifts (safe to run more than once)."

    def handle(self, *args, **options):
        for name, email in VOLUNTEERS:
            Volunteer.objects.get_or_create(email=email, defaults={"name": name})
        today = timezone.localdate()
        created = 0
        for offset in (1, 2, 3):
            for title, start, end, place, capacity in SHIFTS:
                _, was_created = Shift.objects.get_or_create(
                    title=title, date=today + timedelta(days=offset), start_time=start,
                    defaults={"end_time": end, "location": place, "capacity": capacity},
                )
                created += was_created
        self.stdout.write(self.style.SUCCESS(f"Demo data ready ({created} new shifts)."))
