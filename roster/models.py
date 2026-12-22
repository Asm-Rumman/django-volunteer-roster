from django.core.exceptions import ValidationError
from django.db import models


class Volunteer(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True)
    active = models.BooleanField(default=True, help_text="Inactive volunteers cannot be assigned to shifts.")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Shift(models.Model):
    title = models.CharField(max_length=150)
    date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    location = models.CharField(max_length=150, blank=True)
    capacity = models.PositiveSmallIntegerField(default=3, help_text="Maximum number of volunteers.")

    class Meta:
        ordering = ["date", "start_time"]

    def __str__(self):
        return f"{self.title} ({self.date:%d %b %Y}, {self.start_time:%H:%M}-{self.end_time:%H:%M})"

    def clean(self):
        if self.end_time and self.start_time and self.end_time <= self.start_time:
            raise ValidationError("A shift must end after it starts.")
        if self.capacity is not None and self.capacity < 1:
            raise ValidationError("Capacity must be at least 1.")

    @property
    def filled(self):
        return self.assignments.count()

    @property
    def spots_left(self):
        return max(self.capacity - self.filled, 0)

    @property
    def is_full(self):
        return self.spots_left == 0


class Assignment(models.Model):
    volunteer = models.ForeignKey(Volunteer, on_delete=models.CASCADE, related_name="assignments")
    shift = models.ForeignKey(Shift, on_delete=models.CASCADE, related_name="assignments")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["shift__date", "shift__start_time", "volunteer__name"]
        constraints = [
            models.UniqueConstraint(fields=["volunteer", "shift"], name="unique_volunteer_per_shift"),
        ]

    def __str__(self):
        return f"{self.volunteer} -> {self.shift}"

    def clean(self):
        # Related objects may be missing when a form failed earlier validation.
        if not (self.volunteer_id and self.shift_id):
            return
        if not self.volunteer.active:
            raise ValidationError(f"{self.volunteer} is inactive and cannot be assigned.")

        others = Assignment.objects.filter(shift=self.shift)
        if self.pk:
            others = others.exclude(pk=self.pk)
        if others.filter(volunteer=self.volunteer).exists():
            raise ValidationError(f"{self.volunteer} is already assigned to this shift.")
        if others.count() >= self.shift.capacity:
            raise ValidationError("This shift is already full.")

        clashes = Assignment.objects.filter(
            volunteer=self.volunteer,
            shift__date=self.shift.date,
            shift__start_time__lt=self.shift.end_time,
            shift__end_time__gt=self.shift.start_time,
        ).exclude(shift=self.shift)
        if clashes.exists():
            clash = clashes.first().shift
            raise ValidationError(f"{self.volunteer} already has an overlapping shift: {clash.title}.")
