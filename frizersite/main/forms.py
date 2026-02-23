from datetime import date,datetime,timedelta
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import *
from django.core.exceptions import ValidationError

class CustomUserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("username", "password1", "password2")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
       
        for field in self.fields.values():
            field.help_text = None

class TerminForm(forms.ModelForm):
    class Meta:
        model = Termin
        fields = ["frizer", "usluga", "datum", "vrijeme", "napomena","status"]
        widgets = {
            "datum": forms.DateInput(attrs={"type": "date"}),
            "vrijeme": forms.TimeInput(attrs={"type": "time"}),
            "napomena": forms.Textarea(attrs={"rows": 3}),
        }
    
    def clean(self):
        cleaned_data = super().clean()
        frizer = cleaned_data.get("frizer")
        datum = cleaned_data.get("datum")
        vrijeme = cleaned_data.get("vrijeme")
        usluga = cleaned_data.get("usluga")

        if frizer and datum and vrijeme and usluga:
            
            trajanje_novi = timedelta(minutes=usluga.trajanje)
            start_novi = datetime.combine(datum, vrijeme)
            end_novi = start_novi + trajanje_novi

            
            if start_novi < datetime.now():
                raise ValidationError("Datum i vrijeme ne mogu biti u prošlosti.")
           
            termini = Termin.objects.filter(frizer=frizer, datum=datum, status="rezerviran")
            if self.instance.pk:
                termini = termini.exclude(pk=self.instance.pk)  

            for t in termini:
             
                trajanje_postojeci = timedelta(minutes=t.usluga.trajanje)
                start_postojeci = datetime.combine(t.datum, t.vrijeme)
                end_postojeci = start_postojeci + trajanje_postojeci

                
                if (start_novi < end_postojeci) and (end_novi > start_postojeci):
                    raise ValidationError("Termin se preklapa s drugim terminom. Odaberite drugo vrijeme.")