from django.shortcuts import render
from rest_framework import generics, permissions, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, extend_schema_view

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


@extend_schema_view(
    list=extend_schema(
        tags=["Menu"],
        summary="List menu items",
        description="Public endpoint. No authentication is required.",
        auth=[],
    ),
    retrieve=extend_schema(
        tags=["Menu"],
        summary="Get a menu item",
        description="Public endpoint. No authentication is required.",
        auth=[],
    ),
    create=extend_schema(
        tags=["Menu"],
        summary="Create a menu item",
        description="Staff-only. Requires a staff user's token.",
    ),
    update=extend_schema(tags=["Menu"], summary="Update a menu item", description="Staff-only."),
    partial_update=extend_schema(tags=["Menu"], summary="Partially update a menu item", description="Staff-only."),
    destroy=extend_schema(tags=["Menu"], summary="Delete a menu item", description="Staff-only."),
)
class MenuItemViewSet(viewsets.ModelViewSet):
    queryset = MenuItem.objects.all()
    serializer_class = MenuItemSerializer
    permission_classes = [PublicReadOnlyOrAdmin]


@extend_schema_view(
    list=extend_schema(
        tags=["Tables"],
        summary="List active tables",
        description=(
            "Public endpoint. Optional filters: party_size, date (YYYY-MM-DD), "
            "and slot (10-20) to find available tables."
        ),
        auth=[],
    ),
    retrieve=extend_schema(
        tags=["Tables"],
        summary="Get a table",
        description="Public endpoint. No authentication is required.",
        auth=[],
    ),
    create=extend_schema(tags=["Tables"], summary="Create a table", description="Staff-only."),
    update=extend_schema(tags=["Tables"], summary="Update a table", description="Staff-only."),
    partial_update=extend_schema(tags=["Tables"], summary="Partially update a table", description="Staff-only."),
    destroy=extend_schema(tags=["Tables"], summary="Delete a table", description="Staff-only."),
)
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


@extend_schema_view(
    list=extend_schema(
        tags=["Bookings"],
        summary="List all bookings",
        description="Staff-only. Requires a staff user's token.",
    ),
    retrieve=extend_schema(tags=["Bookings"], summary="Get a booking", description="Staff-only."),
    create=extend_schema(
        tags=["Bookings"],
        summary="Create a booking",
        description=(
            "Public endpoint. Authentication is not required. Provide the guest, "
            "date, time slot (10-20), and party size. A suitable available table "
            "is assigned automatically when table is omitted."
        ),
        auth=[],
    ),
    update=extend_schema(tags=["Bookings"], summary="Update a booking", description="Staff-only."),
    partial_update=extend_schema(tags=["Bookings"], summary="Partially update a booking", description="Staff-only."),
    destroy=extend_schema(tags=["Bookings"], summary="Delete a booking", description="Staff-only."),
)
class BookingViewSet(viewsets.ModelViewSet):
    queryset = Booking.objects.all()
    serializer_class = BookingSerializer
    permission_classes = [PublicBookingCreateOrAdmin]


@extend_schema_view(
    post=extend_schema(
        tags=["Authentication"],
        summary="Register a user",
        description="Create a normal customer account. This does not grant staff or admin permissions.",
        auth=[],
    )
)
class RegisterView(generics.CreateAPIView):
    serializer_class = RegistrationSerializer
    permission_classes = [permissions.AllowAny]


class ObtainTokenView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        tags=["Authentication"],
        summary="Obtain an API token",
        description="Submit username and password to receive a token for authenticated requests.",
        auth=[],
        responses={200: {"type": "object", "properties": {"token": {"type": "string"}}}},
    )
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
