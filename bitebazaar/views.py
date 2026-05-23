# views.py — All view functions for BiteBazaar
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from .models import Restaurant, MenuItem, Order, OrderItem
import json


# ─────────────────────────────────────────────
#  HOME PAGE
# ─────────────────────────────────────────────
def home(request):
    """Landing page showing featured restaurants."""
    restaurants = Restaurant.objects.filter(is_open=True)[:6]
    return render(request, "bitebazaar/home.html", {"restaurants": restaurants})


# ─────────────────────────────────────────────
#  AUTHENTICATION
# ─────────────────────────────────────────────
def register_view(request):
    """Handle user registration (GET: show form, POST: create account)."""
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")
        confirm = request.POST.get("confirm_password", "")

        # Basic validation
        if not username or not email or not password:
            messages.error(request, "All fields are required.")
        elif password != confirm:
            messages.error(request, "Passwords do not match.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken.")
        else:
            user = User.objects.create_user(
                username=username, email=email, password=password
            )
            login(request, user)
            messages.success(request, f"Welcome to BiteBazaar, {username}!")
            return redirect("home")

    return render(request, "bitebazaar/register.html")


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect(request.GET.get("next", "home"))
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, "bitebazaar/login.html")


def logout_view(request):
    """Log out the current user."""
    logout(request)
    messages.info(request, "You've been logged out. See you soon!")
    return redirect("home")


# ─────────────────────────────────────────────
#  RESTAURANTS
# ─────────────────────────────────────────────
def restaurant_list(request):
    """Show all open restaurants, with optional search."""
    query = request.GET.get("q", "").strip()
    restaurants = Restaurant.objects.filter(is_open=True)
    if query:
        restaurants = restaurants.filter(name__icontains=query)
    return render(
        request,
        "bitebazaar/restaurant_list.html",
        {"restaurants": restaurants, "query": query},
    )


def menu_view(request, restaurant_id):
    """Show the menu for a specific restaurant."""
    restaurant = get_object_or_404(Restaurant, pk=restaurant_id)
    menu_items = restaurant.menu_items.filter(is_available=True)

    # Group items by category for a cleaner menu display
    categories = {}
    for item in menu_items:
        cat = item.get_category_display()
        categories.setdefault(cat, []).append(item)

    return render(
        request,
        "bitebazaar/menu.html",
        {"restaurant": restaurant, "categories": categories},
    )


# ─────────────────────────────────────────────
#  CART  (session-based, no DB until checkout)
# ─────────────────────────────────────────────
def get_cart(request):
    """Return the current cart dict from session."""
    return request.session.get("cart", {})


def save_cart(request, cart):
    request.session["cart"] = cart
    request.session.modified = True


def add_to_cart(request, item_id):
    """Add a MenuItem to the session cart (AJAX-friendly)."""
    if request.method == "POST":
        item = get_object_or_404(MenuItem, pk=item_id, is_available=True)
        cart = get_cart(request)

        # Store restaurant id alongside to enforce single-restaurant rule
        cart_restaurant = cart.get("restaurant_id")
        if cart_restaurant and str(cart_restaurant) != str(item.restaurant_id):
            return JsonResponse(
                {
                    "success": False,
                    "message": "Your cart has items from another restaurant. Please clear the cart first.",
                },
                status=400,
            )

        cart["restaurant_id"] = item.restaurant_id
        items = cart.setdefault("items", {})
        key = str(item_id)
        if key in items:
            items[key]["qty"] += 1
        else:
            items[key] = {
                "name": item.name,
                "price": float(item.price),
                "qty": 1,
            }
        save_cart(request, cart)

        total_items = sum(v["qty"] for v in items.values())
        return JsonResponse({"success": True, "total_items": total_items})
    return JsonResponse({"success": False}, status=405)


def remove_from_cart(request, item_id):
    """Decrease quantity or remove a menu item from the cart."""
    cart = get_cart(request)
    items = cart.get("items", {})
    key = str(item_id)
    if key in items:
        if items[key]["qty"] > 1:
            items[key]["qty"] -= 1
        else:
            del items[key]
    if not items:
        cart = {}  # Reset the whole cart if empty
    save_cart(request, cart)
    return redirect("cart")


def cart_view(request):
    """Display the shopping cart."""
    cart = get_cart(request)
    items = cart.get("items", {})
    restaurant = None
    if cart.get("restaurant_id"):
        restaurant = Restaurant.objects.filter(pk=cart["restaurant_id"]).first()

    # Build display list
    cart_items = []
    total = 0
    for item_id, data in items.items():
        subtotal = data["price"] * data["qty"]
        total += subtotal
        cart_items.append(
            {
                "id": item_id,
                "name": data["name"],
                "price": data["price"],
                "qty": data["qty"],
                "subtotal": subtotal,
            }
        )

    return render(
        request,
        "bitebazaar/cart.html",
        {"cart_items": cart_items, "total": total, "restaurant": restaurant},
    )


def clear_cart(request):
    """Empty the entire cart."""
    request.session["cart"] = {}
    request.session.modified = True
    return redirect("cart")


# ─────────────────────────────────────────────
#  ORDER
# ─────────────────────────────────────────────
@login_required
def place_order(request):
    """Save the order to DB and redirect to confirmation page."""
    cart = get_cart(request)
    items = cart.get("items", {})

    if not items:
        messages.error(request, "Your cart is empty.")
        return redirect("cart")

    if request.method == "POST":
        delivery_address = request.POST.get("delivery_address", "").strip()
        phone_number = request.POST.get("phone_number", "").strip()
        special_instructions = request.POST.get("special_instructions", "").strip()

        if not delivery_address or not phone_number:
            messages.error(request, "Address and phone number are required.")
            return redirect("cart")

        restaurant = get_object_or_404(Restaurant, pk=cart["restaurant_id"])

        # Calculate total
        total = sum(d["price"] * d["qty"] for d in items.values())

        # Create the Order
        order = Order.objects.create(
            user=request.user,
            restaurant=restaurant,
            total_price=total,
            delivery_address=delivery_address,
            phone_number=phone_number,
            special_instructions=special_instructions,
        )

        # Create OrderItem records
        for item_id, data in items.items():
            menu_item = get_object_or_404(MenuItem, pk=int(item_id))
            OrderItem.objects.create(
                order=order, menu_item=menu_item, quantity=data["qty"]
            )

        # Clear the session cart
        request.session["cart"] = {}
        request.session.modified = True

        messages.success(request, "Order placed! The restaurant will call you shortly.")
        return redirect("order_confirmation", order_id=order.id)

    return redirect("cart")


@login_required
def order_confirmation(request, order_id):
    """Show the final order summary / confirmation page."""
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "bitebazaar/order_confirmation.html", {"order": order})


@login_required
def my_orders(request):
    """List all past orders for the logged-in user."""
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "bitebazaar/my_orders.html", {"orders": orders})
