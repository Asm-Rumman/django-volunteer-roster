import csv
import io
from datetime import date, time, timedelta

from django.test import TestCase
from django.urls import reverse

from roster.models import Assignment, Shift, Volunteer


class ViewTests(TestCase):
    def setUp(self):
        self.shift = Shift.objects.create(
            title="Packing", date=date.today() + timedelta(days=1),
            start_time=time(9, 0), end_time=time(12, 0), capacity=1,
        )
        self.vol = Volunteer.objects.create(name="Vol One", email="one@example.com", phone="000")
        self.vol2 = Volunteer.objects.create(name="Vol Two", email="two@example.com")

    def test_shift_list_shows_upcoming_shift(self):
        response = self.client.get(reverse("roster:shift_list"))
        self.assertContains(response, "Packing")
        self.assertContains(response, "0 / 1")

    def test_past_shifts_hidden_by_default(self):
        Shift.objects.create(title="Old", date=date.today() - timedelta(days=3), start_time=time(9, 0), end_time=time(10, 0))
        self.assertNotContains(self.client.get(reverse("roster:shift_list")), "Old")
        self.assertContains(self.client.get(reverse("roster:shift_list") + "?past=1"), "Old")

    def test_assign_volunteer(self):
        url = reverse("roster:shift_detail", args=[self.shift.pk])
        response = self.client.post(url, {"volunteer": self.vol.pk}, follow=True)
        self.assertContains(response, "assigned")
        self.assertEqual(Assignment.objects.count(), 1)

    def test_full_shift_rejects_second_volunteer(self):
        Assignment.objects.create(volunteer=self.vol, shift=self.shift)
        url = reverse("roster:shift_detail", args=[self.shift.pk])
        self.client.post(url, {"volunteer": self.vol2.pk})
        self.assertEqual(Assignment.objects.count(), 1)

    def test_remove_assignment_requires_post(self):
        a = Assignment.objects.create(volunteer=self.vol, shift=self.shift)
        url = reverse("roster:remove_assignment", args=[a.pk])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url)
        self.assertEqual(Assignment.objects.count(), 0)

    def test_csv_export(self):
        Assignment.objects.create(volunteer=self.vol, shift=self.shift)
        response = self.client.get(reverse("roster:roster_csv", args=[self.shift.pk]))
        rows = list(csv.reader(io.StringIO(response.content.decode())))
        self.assertEqual(rows[0][0], "Shift")
        self.assertEqual(rows[1][4], "Vol One")
        self.assertEqual(len(rows), 2)

    def test_volunteer_list_counts_shifts(self):
        Assignment.objects.create(volunteer=self.vol, shift=self.shift)
        self.assertContains(self.client.get(reverse("roster:volunteer_list")), "Vol One")
