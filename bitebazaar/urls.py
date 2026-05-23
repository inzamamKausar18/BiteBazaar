# bitebazaar/urls.py — URL routing for the BiteBazaar app
from django.urls import path
from . import views

urlpatterns = [
    # Home
    path("", views.home, name="home"),

    # Auth
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Restaurants & Menu
    path("restaurants/", views.restaurant_list, name="restaurant_list"),
    path("restaurant/<int:restaurant_id>/menu/", views.menu_view, name="menu"),

    # Cart
    path("cart/", views.cart_view, name="cart"),
    path("cart/add/<int:item_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/clear/", views.clear_cart, name="clear_cart"),

    # Orders
    path("place-order/", views.place_order, name="place_order"),
    path("order/<int:order_id>/confirmation/", views.order_confirmation, name="order_confirmation"),
    path("my-orders/", views.my_orders, name="my_orders"),
]
