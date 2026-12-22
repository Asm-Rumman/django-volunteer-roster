from django.urls import path

from . import views

app_name = "roster"

urlpatterns = [
    path("", views.shift_list, name="shift_list"),
    path("shifts/<int:pk>/", views.shift_detail, name="shift_detail"),
    path("shifts/<int:pk>/roster.csv", views.roster_csv, name="roster_csv"),
    path("assignments/<int:pk>/remove/", views.remove_assignment, name="remove_assignment"),
    path("volunteers/", views.volunteer_list, name="volunteer_list"),
]
