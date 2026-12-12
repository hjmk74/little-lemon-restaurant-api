
from django.shortcuts import render
from rest_framework import generics, permissions, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking, MenuItem, Table
from .permissions import PublicBookingCreateOrAdmin, PublicReadOnlyOrAdmin
from .serializers import (
    BookingSerializer,
    MenuItemSerializer,
    RegistrationSerializer,
    TableSerializer,
)


def home(request):
    menu_items = MenuItem.objects.all()[:6]
    return render(request, "restaurant/index.html", {"menu_items": menu_items})


class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    permission_classes = [PublicReadOnlyOrAdmin]


class TableViewSet(viewsets.ModelViewSet):
    serializer_class = TableSerializer
    permission_classes = [PublicReadOnlyOrAdmin]

    def get_queryset(self):
        queryset = Table.objects.filter(is_active=True)
        date_value = self.request.query_params.get("date")
        slot_value = self.request.query_params.get("slot")
        party_size_value = self.request.query_params.get("party_size")

        if party_size_value:
            try:
                party_size = int(party_size_value)
            except ValueError:
                return Table.objects.none()
            if party_size < 1 or party_size > 20:
                return Table.objects.none()
            queryset = queryset.filter(seats__gte=party_size)

        if date_value and slot_value:
            from django.utils.dateparse import parse_date

            reservation_date = parse_date(date_value)
            try:
                reservation_slot = int(slot_value)
            except ValueError:
                return Table.objects.none()
            if reservation_date is None or not 10 <= reservation_slot <= 20:
                return Table.objects.none()
            queryset = queryset.exclude(
                bookings__reservation_date=reservation_date,
                bookings__reservation_slot=reservation_slot,
            )

        return queryset.distinct()


class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [PublicBookingCreateOrAdmin]


class RegisterView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [permissions.AllowAny]


class ObtainTokenView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        from django.contrib.auth import authenticate

        username = request.data.get("username", "")
        password = request.data.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if user is None:
            return Response(
                {"detail": "Invalid username or password."},
                status=400,
            )

        token, _ = Token.objects.get_or_create(user=user)
        return Response({"token": token.key})
