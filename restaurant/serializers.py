from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from rest_framework import serializers

from .models import Booking, MenuItem, Table

User = get_user_model()


class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = ["id", "title", "price", "inventory", "description"]


class TableSerializer(serializers.ModelSerializer):
    class Meta:
        model = Table
        fields = ["id", "number", "seats", "is_active"]


class BookingSerializer(serializers.ModelSerializer):
    table = serializers.PrimaryKeyRelatedField(
        queryset=Table.objects.filter(is_active=True),
        required=False,
        allow_null=True,
        default=None,
    )
    table_number = serializers.IntegerField(source="table.number", read_only=True)

    class Meta:
        model = Booking
        fields = ["id", "first_name", "reservation_date", "reservation_slot", "table", "table_number"]
        read_only_fields = ["id", "table_number"]

    def validate_reservation_date(self, value):
        if value < timezone.localdate():
            raise serializers.ValidationError("Choose today or a future date.")
        return value

    def validate_reservation_slot(self, value):
        if not 10 <= value <= 20:
            raise serializers.ValidationError("Choose a reservation slot between 10 and 20.")
        return value

    def validate(self, attrs):
        reservation_date = attrs.get("reservation_date", getattr(self.instance, "reservation_date", None))
        reservation_slot = attrs.get("reservation_slot", getattr(self.instance, "reservation_slot", None))
        selected_table = attrs.get("table", getattr(self.instance, "table", None))

        if reservation_date is not None and reservation_slot is not None:
            if selected_table is None:
                available_tables = Table.objects.filter(is_active=True).exclude(
                    bookings__reservation_date=reservation_date,
                    bookings__reservation_slot=reservation_slot,
                ).order_by("seats", "number")
                selected_table = available_tables.first()
                if selected_table is None:
                    raise serializers.ValidationError({
                        "reservation_slot": "No tables are available for this time. Please choose another slot."
                    })
                attrs["table"] = selected_table

            conflicts = Booking.objects.filter(
                reservation_date=reservation_date,
                reservation_slot=reservation_slot,
                table=selected_table,
            )
            if self.instance is not None:
                conflicts = conflicts.exclude(pk=self.instance.pk)
            if conflicts.exists():
                raise serializers.ValidationError({
                    "table": "This table is already booked for the selected time."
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
