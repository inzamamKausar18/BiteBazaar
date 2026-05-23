# admin.py — Register models so they appear in Django Admin
from django.contrib import admin
from .models import Restaurant, MenuItem, Order, OrderItem


class MenuItemInline(admin.TabularInline):
    """Show menu items directly inside Restaurant admin."""
    model = MenuItem
    extra = 1


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("subtotal",)


@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "contact_number", "cuisine_type", "is_open")
    list_filter = ("is_open", "cuisine_type")
    search_fields = ("name", "location")
    inlines = [MenuItemInline]


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "restaurant", "price", "category", "is_available")
    list_filter = ("category", "is_available", "restaurant")
    search_fields = ("name",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "restaurant", "total_price", "status", "created_at")
    list_filter = ("status",)
    inlines = [OrderItemInline]
