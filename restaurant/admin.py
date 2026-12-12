from django.contrib import admin

from .models import Booking, MenuItem, Table


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "price", "inventory")
    search_fields = ("title",)


@admin.register(Table)
class TableAdmin(admin.ModelAdmin):
    list_display = ("number", "seats", "is_active")
    list_filter = ("is_active", "seats")
    search_fields = ("number",)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "reservation_date", "reservation_slot", "table")
    list_filter = ("reservation_date", "table")
    search_fields = ("first_name",)
