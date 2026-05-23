# models.py — Database models for BiteBazaar
from django.db import models
from django.contrib.auth.models import User


class Restaurant(models.Model):
    """Represents a local restaurant or dhaba listed on the platform."""
    name = models.CharField(max_length=200)
    location = models.CharField(max_length=300)
    contact_number = models.CharField(max_length=15)
    description = models.TextField(blank=True)
    cuisine_type = models.CharField(max_length=100, default="Multi-Cuisine")
    is_open = models.BooleanField(default=True)
    image_url = models.URLField(blank=True)  # Optional banner image URL
    image = models.ImageField(upload_to='profiles/')
    def __str__(self):
        return self.name


class MenuItem(models.Model):
    """Represents a food item on a restaurant's menu."""
    CATEGORY_CHOICES = [
        ("veg", "Veg"),
        ("non_veg", "Non-Veg"),
        ("beverage", "Beverage"),
        ("dessert", "Dessert"),
    ]
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="menu_items"
    )
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    category = models.CharField(
        max_length=20, choices=CATEGORY_CHOICES, default="veg"
    )
    is_available = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.restaurant.name})"


class Order(models.Model):
    """Represents a food order placed by a user."""
    STATUS_CHOICES = [
        ("pending", "Pending Confirmation"),
        ("confirmed", "Confirmed"),
        ("preparing", "Preparing"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders")
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE, related_name="orders"
    )
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    delivery_address = models.TextField()
    phone_number = models.CharField(max_length=15)
    special_instructions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} by {self.user.username} from {self.restaurant.name}"


class OrderItem(models.Model):
    """Line items inside an Order."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def subtotal(self):
        return self.menu_item.price * self.quantity

    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name}"
