from django.urls import path
from . import views


urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("investment/", views.investment_form, name="investment_form"),
]