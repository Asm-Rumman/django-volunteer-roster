from django import forms

from .models import Assignment, Volunteer


class AssignmentForm(forms.ModelForm):
    """Pick an active volunteer for one given shift. All rules live in Assignment.clean()."""

    class Meta:
        model = Assignment
        fields = ["volunteer"]

    def __init__(self, *args, shift, **kwargs):
        super().__init__(*args, **kwargs)
        self.shift = shift
        self.instance.shift = shift
        assigned = shift.assignments.values_list("volunteer_id", flat=True)
        self.fields["volunteer"].queryset = Volunteer.objects.filter(active=True).exclude(pk__in=assigned)
