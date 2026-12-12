from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from .models import Booking, MenuItem

User = get_user_model()


class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = ["id", "title", "price", "inventory", "description"]


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ["id", "first_name", "reservation_date", "reservation_slot"]
        read_only_fields = ["id"]

    def validate_reservation_date(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("Choose today or a future date.")
        return value

    def validate_reservation_slot(self, value):
        if not 10 <= value <= 20:
            raise serializers.ValidationError("Choose a reservation slot between 10 and 20.")
        return value

    def validate(self, attrs):
        reservation_date = attrs.get(
            "reservation_date",
            getattr(self.instance, "reservation_date", None),
        )
        reservation_slot = attrs.get(
            "reservation_slot",
            getattr(self.instance, "reservation_slot", None),
        )

        if reservation_date is not None and reservation_slot is not None:
            existing_bookings = Booking.objects.filter(
                reservation_date=reservation_date,
                reservation_slot=reservation_slot,
            )
            if self.instance is not None:
                existing_bookings = existing_bookings.exclude(pk=self.instance.pk)
            if existing_bookings.exists():
                raise serializers.ValidationError({
                    "reservation_slot": "This time slot is already booked. Please choose another time."
                })

        return attrs


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)
