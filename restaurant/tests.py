from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Booking, MenuItem, Table


class RestaurantApiTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.menu_item = MenuItem.objects.create(
            title="Greek Salad",
            price="12.50",
            inventory=8,
            description="Fresh salad",
        )
        self.user = get_user_model().objects.create_user(
            username="sam", password="StrongPass123!"
        )
        self.admin = get_user_model().objects.create_user(
            username="admin",
            password="AdminPass123!",
            is_staff=True,
        )

    def test_home_page_returns_html(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Little Lemon")

    @override_settings(STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    })
    def test_swagger_ui_is_public(self):
        response = self.client.get("/api/docs/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "swagger-ui")

    def test_openapi_schema_is_public_and_documents_api(self):
        response = self.client.get("/api/schema/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("/api/menu/", response.data["paths"])
        self.assertIn("/api/tables/", response.data["paths"])
        self.assertIn("/api/bookings/", response.data["paths"])

    def test_menu_list(self):
        response = self.client.get("/api/menu/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["title"], "Greek Salad")

    def test_menu_item_detail(self):
        response = self.client.get(f"/api/menu/{self.menu_item.id}/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["price"], "12.50")

    def test_create_menu_item(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(
            "/api/menu/",
            {
                "title": "Pasta",
                "price": "15.00",
                "inventory": 5,
                "description": "House pasta",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(MenuItem.objects.filter(title="Pasta").exists())

    def test_update_menu_item(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(
            f"/api/menu/{self.menu_item.id}/",
            {"price": "13.00"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.menu_item.refresh_from_db()
        self.assertEqual(str(self.menu_item.price), "13.00")

    def test_delete_menu_item(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.delete(
            f"/api/menu/{self.menu_item.id}/"
        )
        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            MenuItem.objects.filter(pk=self.menu_item.pk).exists()
        )

    def test_create_booking(self):
        payload = {
            "first_name": "Taylor",
            "reservation_date": (
                timezone.localdate() + timedelta(days=2)
            ).isoformat(),
            "reservation_slot": 14,
        }
        response = self.client.post(
            "/api/bookings/", payload, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Booking.objects.count(), 1)
        self.assertEqual(Booking.objects.first().first_name, "Taylor")

    def test_same_time_can_be_booked_at_different_tables(self):
        reservation_date = timezone.localdate() + timedelta(days=3)
        first = Booking.objects.create(
            first_name="Taylor",
            reservation_date=reservation_date,
            reservation_slot=14,
        )
        response = self.client.post(
            "/api/bookings/",
            {
                "first_name": "Jordan",
                "reservation_date": reservation_date.isoformat(),
                "reservation_slot": 14,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Booking.objects.count(), 2)
        second = Booking.objects.exclude(pk=first.pk).get()
        self.assertNotEqual(first.table_id, second.table_id)

    def test_reject_booking_when_all_tables_are_taken(self):
        reservation_date = timezone.localdate() + timedelta(days=4)
        tables = list(Table.objects.filter(is_active=True))
        for table in tables:
            Booking.objects.create(
                first_name=f"Guest {table.number}",
                reservation_date=reservation_date,
                reservation_slot=16,
                table=table,
            )
        response = self.client.post(
            "/api/bookings/",
            {
                "first_name": "Late Guest",
                "reservation_date": reservation_date.isoformat(),
                "reservation_slot": 16,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("reservation_slot", response.data)

    def test_allow_different_booking_slots_on_same_date(self):
        reservation_date = timezone.localdate() + timedelta(days=3)
        Booking.objects.create(
            first_name="Taylor",
            reservation_date=reservation_date,
            reservation_slot=14,
        )
        response = self.client.post(
            "/api/bookings/",
            {
                "first_name": "Jordan",
                "reservation_date": reservation_date.isoformat(),
                "reservation_slot": 15,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Booking.objects.count(), 2)

    def test_reject_booking_when_party_exceeds_table_capacity(self):
        reservation_date = timezone.localdate() + timedelta(days=5)
        small_table = Table.objects.get(number=1)
        response = self.client.post(
            "/api/bookings/",
            {
                "first_name": "Large Group",
                "reservation_date": reservation_date.isoformat(),
                "reservation_slot": 12,
                "party_size": 5,
                "table": small_table.id,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("party_size", response.data)

    def test_booking_response_includes_assigned_table(self):
        response = self.client.post(
            "/api/bookings/",
            {
                "first_name": "Taylor",
                "reservation_date": (timezone.localdate() + timedelta(days=6)).isoformat(),
                "reservation_slot": 13,
                "party_size": 3,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertIsNotNone(response.data["table"])
        self.assertIsNotNone(response.data["table_number"])
        self.assertGreaterEqual(
            Table.objects.get(pk=response.data["table"]).seats,
            3,
        )

    def test_reject_past_booking(self):
        payload = {
            "first_name": "Taylor",
            "reservation_date": (
                timezone.localdate() - timedelta(days=1)
            ).isoformat(),
            "reservation_slot": 14,
        }
        response = self.client.post(
            "/api/bookings/", payload, format="json"
        )
        self.assertEqual(response.status_code, 400)

    def test_public_table_list(self):
        response = self.client.get("/api/tables/")
        self.assertEqual(response.status_code, 200)
        self.assertGreaterEqual(len(response.data), 1)
        self.assertIn("seats", response.data[0])

    def test_table_availability_filters_booked_tables(self):
        reservation_date = timezone.localdate() + timedelta(days=7)
        occupied_table = Table.objects.get(number=1)
        Booking.objects.create(
            first_name="Taylor",
            reservation_date=reservation_date,
            reservation_slot=14,
            table=occupied_table,
        )
        response = self.client.get(
            "/api/tables/",
            {
                "date": reservation_date.isoformat(),
                "slot": 14,
                "party_size": 2,
            },
        )
        self.assertEqual(response.status_code, 200)
        available_ids = [table["id"] for table in response.data]
        self.assertNotIn(occupied_table.id, available_ids)
        self.assertTrue(available_ids)

    def test_booking_list(self):
        self.client.force_authenticate(user=self.admin)
        Booking.objects.create(
            first_name="Taylor",
            reservation_date=timezone.localdate() + timedelta(days=1),
            reservation_slot=14,
        )
        response = self.client.get("/api/bookings/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data[0]["first_name"], "Taylor")

    def test_anonymous_user_cannot_modify_menu(self):
        response = self.client.post(
            "/api/menu/",
            {"title": "Pasta", "price": "15.00", "inventory": 5},
            format="json",
        )
        self.assertEqual(response.status_code, 401)

    def test_anonymous_user_cannot_list_bookings(self):
        response = self.client.get("/api/bookings/")
        self.assertEqual(response.status_code, 401)

    def test_registration(self):
        response = self.client.post(
            "/api/registration/",
            {
                "username": "newuser",
                "email": "new@example.com",
                "password": "AnotherStrong123!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(
            get_user_model().objects.filter(username="newuser").exists()
        )

    def test_token_login(self):
        response = self.client.post(
            "/api/token/",
            {
                "username": "sam",
                "password": "StrongPass123!",
            },
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("token", response.data)
