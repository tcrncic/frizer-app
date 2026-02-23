from django.db import models
from django.contrib.auth.models import User
# Create your models here.

class Frizer(models.Model):
    ime = models.CharField(max_length=100)
    prezime = models.CharField(max_length=100)
    telefon = models.CharField(max_length=20)
    zaposlen_od = models.DateField()
    

    def __str__(self):
        return f"{self.ime} {self.prezime}"


class Usluga(models.Model):
    naziv = models.CharField(max_length=100)
    trajanje = models.PositiveIntegerField()
    cijena = models.DecimalField(max_digits=6, decimal_places=2)
    opis = models.TextField(blank=True)

    def __str__(self):
        return f"{self.naziv} ({self.cijena} €)"


class Termin(models.Model):
    STATUS_CHOICES = [
        ("rezerviran", "Rezerviran"),
        ("otkazan", "Otkazan"),
        ("zavrsen", "Završen"),
    ]

    korisnik = models.ForeignKey(User, on_delete=models.CASCADE)
    frizer = models.ForeignKey(Frizer, on_delete=models.CASCADE)
    usluga = models.ForeignKey(Usluga, on_delete=models.CASCADE)

    datum = models.DateField()
    vrijeme = models.TimeField()
    napomena = models.TextField(blank=True)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="rezerviran"
    )

    kreirano = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.korisnik.username} - {self.usluga.naziv} ({self.datum})"

    class Meta:
        ordering = ["-datum", "-vrijeme"]
        unique_together = ["frizer", "datum", "vrijeme"]