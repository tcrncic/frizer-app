from django.shortcuts import render,redirect
from django.views.generic import ListView,CreateView,UpdateView, DeleteView
from django.contrib.auth.views import LoginView
from django.urls import reverse_lazy
from .models import *
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.mixins import LoginRequiredMixin,UserPassesTestMixin
from datetime import datetime, timedelta
from django.utils import timezone
from .forms import *
# Create your views here.

def redirect_root(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    else:
        return redirect("login")
    
##REG
class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = "register.html"
    success_url = reverse_lazy("login")

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:       
            return redirect("/dashboard/")       
        return super().dispatch(request, *args, **kwargs)
    
class CustomLoginView(LoginView):
    template_name = "registration/login.html"
    redirect_authenticated_user = True

##FRIZER
class FrizerListView(ListView):
    model = Frizer
    template_name = "frizer_list.html"

##USLUGA
class UslugaListView(ListView):
    model = Usluga
    template_name = "usluga_list.html"

##TERMIN
class TerminListView(ListView):
    model = Termin
    template_name = "termin_list.html"

    def get_queryset(self):
        queryset = super().get_queryset()
        query = self.request.GET.get("q")

        if query:
            queryset = queryset.filter(usluga__naziv__icontains=query)

        return queryset

class TerminCreateView(LoginRequiredMixin, CreateView):
    model = Termin
    form_class = TerminForm
    template_name = "termin_form.html"
    success_url = reverse_lazy("termin_list")

    def form_valid(self, form):
        form.instance.korisnik = self.request.user
        form.instance.status = "rezerviran"
        return super().form_valid(form)
    
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        if not getattr(self, 'object', None):
            form.fields.pop("status", None)
        return form
    
class TerminUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Termin
    form_class = TerminForm
    template_name = "termin_form.html"
    success_url = reverse_lazy("termin_list")

    def test_func(self):
        termin = self.get_object()
        return self.request.user == termin.korisnik
    
    def dispatch(self, request, *args, **kwargs):
        termin = self.get_object()
        if termin.status in ["otkazan", "zavrsen"]:
            return redirect("termin_list")
        return super().dispatch(request, *args, **kwargs)
    
class TerminDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Termin
    template_name = "termin_confirm_delete.html"
    success_url = reverse_lazy("termin_list")

    def test_func(self):
        termin = self.get_object()
        return self.request.user == termin.korisnik
    
class TerminDashboard(LoginRequiredMixin, ListView):
    model = Termin
    template_name = "dashboard.html"
    context_object_name = "termini"

    def get_queryset(self):
        queryset = Termin.objects.filter(korisnik=self.request.user).order_by("-datum", "-vrijeme")
        now = timezone.now()

        for termin in queryset:
            if termin.status == "rezerviran":
              
                termin_datetime = timezone.make_aware(datetime.combine(termin.datum, termin.vrijeme))
              
                kraj = termin_datetime + timedelta(minutes=termin.usluga.trajanje)

                
                if kraj <= now:
                    termin.status = "zavrsen"
                    termin.save()

        return queryset