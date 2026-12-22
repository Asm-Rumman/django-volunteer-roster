from datetime import date, time, timedelta

from django.core.exceptions import ValidationError
from django.test import TestCase

from roster.models import Assignment, Shift, Volunteer


def make_shift(title="Packing", start=(9, 0), end=(12, 0), capacity=2, day=None):
    return Shift.objects.create(
        title=title,
        date=day or date.today() + timedelta(days=1),
        start_time=time(*start),
        end_time=time(*end),
        capacity=capacity,
    )


def make_volunteer(n=1, active=True):
    return Volunteer.objects.create(name=f"Vol {n}", email=f"v{n}@example.com", active=active)


class ShiftTests(TestCase):
    def test_end_must_be_after_start(self):
        shift = Shift(title="Bad", date=date.today(), start_time=time(10, 0), end_time=time(9, 0), capacity=1)
        with self.assertRaises(ValidationError):
            shift.full_clean()

    def test_spots_left_and_is_full(self):
        shift = make_shift(capacity=1)
        self.assertEqual(shift.spots_left, 1)
        Assignment.objects.create(volunteer=make_volunteer(1), shift=shift)
        self.assertEqual(shift.spots_left, 0)
        self.assertTrue(shift.is_full)


class AssignmentRuleTests(TestCase):
    def test_cannot_assign_inactive_volunteer(self):
        a = Assignment(volunteer=make_volunteer(1, active=False), shift=make_shift())
        with self.assertRaises(ValidationError):
            a.full_clean()

    def test_cannot_exceed_capacity(self):
        shift = make_shift(capacity=1)
        Assignment.objects.create(volunteer=make_volunteer(1), shift=shift)
        extra = Assignment(volunteer=make_volunteer(2), shift=shift)
        with self.assertRaisesMessage(ValidationError, "full"):
            extra.full_clean()

    def test_cannot_assign_same_volunteer_twice(self):
        shift, vol = make_shift(), make_volunteer(1)
        Assignment.objects.create(volunteer=vol, shift=shift)
        with self.assertRaises(ValidationError):
            Assignment(volunteer=vol, shift=shift).full_clean()

    def test_overlapping_shifts_are_rejected(self):
        vol = make_volunteer(1)
        Assignment.objects.create(volunteer=vol, shift=make_shift("A", (9, 0), (12, 0)))
        overlap = make_shift("B", (11, 0), (14, 0))
        with self.assertRaisesMessage(ValidationError, "overlapping"):
            Assignment(volunteer=vol, shift=overlap).full_clean()

    def test_back_to_back_shifts_are_allowed(self):
        vol = make_volunteer(1)
        Assignment.objects.create(volunteer=vol, shift=make_shift("A", (9, 0), (12, 0)))
        Assignment(volunteer=vol, shift=make_shift("B", (12, 0), (14, 0))).full_clean()

    def test_same_hours_on_different_days_are_allowed(self):
        vol = make_volunteer(1)
        day1 = date.today() + timedelta(days=1)
        Assignment.objects.create(volunteer=vol, shift=make_shift("A", day=day1))
        Assignment(volunteer=vol, shift=make_shift("B", day=day1 + timedelta(days=1))).full_clean()
