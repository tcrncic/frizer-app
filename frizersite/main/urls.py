from django.urls import path
from .views import *

urlpatterns = [
    path("", redirect_root, name="root_redirect"),

    path("frizeri/", FrizerListView.as_view(), name="frizer_list"),
    path("usluge/", UslugaListView.as_view(), name="usluga_list"),

    path("registracija/", RegisterView.as_view(), name="register"),
    path("accounts/login/", CustomLoginView.as_view(), name="login"),

    path("termini/", TerminListView.as_view(), name="termin_list"),
    path("termin/novi/", TerminCreateView.as_view(), name="termin_create"),
    path("dashboard/", TerminDashboard.as_view(), name="dashboard"),
    path("termin/<int:pk>/edit/", TerminUpdateView.as_view(), name="termin_update"),
    path("termin/<int:pk>/delete/", TerminDeleteView.as_view(), name="termin_delete"),
]