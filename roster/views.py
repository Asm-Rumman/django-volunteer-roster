import csv

from django.contrib import messages
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AssignmentForm
from .models import Assignment, Shift, Volunteer


def shift_list(request):
    today = timezone.localdate()
    show_past = request.GET.get("past") == "1"
    shifts = Shift.objects.annotate(filled_count=Count("assignments"))
    shifts = shifts.filter(date__lt=today) if show_past else shifts.filter(date__gte=today)
    return render(request, "roster/shift_list.html", {"shifts": shifts, "show_past": show_past})


def shift_detail(request, pk):
    shift = get_object_or_404(Shift, pk=pk)
    if request.method == "POST":
        form = AssignmentForm(request.POST, shift=shift)
        if form.is_valid():
            assignment = form.save()
            messages.success(request, f"{assignment.volunteer} assigned.")
            return redirect("roster:shift_detail", pk=shift.pk)
    else:
        form = AssignmentForm(shift=shift)
    return render(request, "roster/shift_detail.html", {"shift": shift, "form": form, "assignments": shift.assignments.select_related("volunteer")})


@require_POST
def remove_assignment(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk)
    shift_pk = assignment.shift_id
    messages.info(request, f"{assignment.volunteer} removed from the shift.")
    assignment.delete()
    return redirect("roster:shift_detail", pk=shift_pk)


def volunteer_list(request):
    volunteers = Volunteer.objects.annotate(shift_count=Count("assignments"))
    return render(request, "roster/volunteer_list.html", {"volunteers": volunteers})


def roster_csv(request, pk):
    shift = get_object_or_404(Shift, pk=pk)
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="roster-shift-{shift.pk}.csv"'
    writer = csv.writer(response)
    writer.writerow(["Shift", "Date", "Start", "End", "Volunteer", "Email", "Phone"])
    for a in shift.assignments.select_related("volunteer"):
        v = a.volunteer
        writer.writerow([shift.title, shift.date.isoformat(), shift.start_time.strftime("%H:%M"), shift.end_time.strftime("%H:%M"), v.name, v.email, v.phone])
    return response
