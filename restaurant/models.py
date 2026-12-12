from django.core.validators import MinValueValidator
from django.db import models


class MenuItem(models.Model):
    title = models.CharField(max_length=100)
    price = models.DecimalField(max_digits=6, decimal_places=2, validators=[MinValueValidator(0)])
    inventory = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["title"]

    def __str__(self):
        return self.title


class Table(models.Model):
    number = models.PositiveSmallIntegerField(unique=True)
    seats = models.PositiveSmallIntegerField(default=2)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["number"]

    def __str__(self):
        return f"Table {self.number} ({self.seats} seats)"


class Booking(models.Model):
    first_name = models.CharField(max_length=100)
    reservation_date = models.DateField()
    reservation_slot = models.PositiveSmallIntegerField(default=10)
    party_size = models.PositiveSmallIntegerField(default=2)
    table = models.ForeignKey(Table, on_delete=models.PROTECT, related_name="bookings", default=1)

    class Meta:
        ordering = ["reservation_date", "reservation_slot", "table__number"]
        constraints = [
            models.UniqueConstraint(
                fields=["reservation_date", "reservation_slot", "table"],
                name="unique_booking_table_date_slot",
            )
        ]

    def __str__(self):
        return f"{self.first_name} - {self.reservation_date} ({self.reservation_slot})"
