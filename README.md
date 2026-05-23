# 🍛 BiteBazaar — Local Food Delivery Platform

A beginner-friendly Django web application for ordering food from local
restaurants and dhabas near a college campus.  No Swiggy. No Zomato.
Just your neighbourhood favourites, online.

---

## 📁 Project Folder Structure

```
BiteBazaar/
├── manage.py                        ← Django management script
├── requirements.txt                 ← Python dependencies
├── db.sqlite3                       ← Auto-created database (after migrations)
│
├── BiteBazaar_project/              ← Django project config package
│   ├── __init__.py
│   ├── settings.py                  ← All project settings
│   ├── urls.py                      ← Root URL routing
│   └── wsgi.py
│
└── bitebazaar/                      ← Main app
    ├── __init__.py
    ├── admin.py                     ← Admin panel registrations
    ├── apps.py
    ├── models.py                    ← Database models (Restaurant, MenuItem, Order…)
    ├── views.py                     ← All page logic / controllers
    ├── urls.py                      ← App-level URL patterns
    │
    ├── fixtures/
    │   └── sample_data.json         ← Demo restaurants & menu items
    │
    ├── templates/
    │   └── bitebazaar/
    │       ├── base.html            ← Shared layout (navbar, footer)
    │       ├── home.html            ← Landing page
    │       ├── login.html           ← Login form
    │       ├── register.html        ← Registration form
    │       ├── restaurant_list.html ← Browse all restaurants
    │       ├── menu.html            ← Restaurant menu with add-to-cart
    │       ├── cart.html            ← Shopping cart + checkout form
    │       ├── order_confirmation.html ← Post-order summary
    │       └── my_orders.html       ← Order history
    │
    └── static/
        └── bitebazaar/
            ├── css/
            │   └── style.css        ← All custom styles
            └── js/
                └── main.js          ← Cart AJAX + toast notifications
```

---

## ⚙️ Step-by-Step Setup Guide

### Step 1 — Install Python & pip
Make sure Python 3.9+ is installed:
```bash
python --version     # Should print Python 3.9.x or higher
pip --version
```

### Step 2 — Create a Virtual Environment (recommended)
```bash
# Navigate to the BiteBazaar folder
cd BiteBazaar

# Create virtual environment
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate
```

### Step 3 — Install Django
```bash
pip install -r requirements.txt
# Or directly:
pip install Django
```

### Step 4 — Run Database Migrations
This creates the SQLite database and all required tables:
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 5 — Load Sample Data (Restaurants + Menu Items)
```bash
python manage.py loaddata bitebazaar/fixtures/sample_data.json
```
This adds 3 restaurants (Sharma Dhaba, Rajesh Fast Food, South Spice Corner)
and 14 menu items so you have something to browse immediately.

### Step 6 — Create a Superuser (for Admin Panel)
```bash
python manage.py createsuperuser
# Enter username, email, and password when prompted
```

### Step 7 — Run the Development Server
```bash
python manage.py runserver
```

Open your browser and go to:  **http://127.0.0.1:8000/**

---

## 🌐 Available Pages

| URL                              | Page                        |
|----------------------------------|-----------------------------|
| `/`                              | Home / Landing Page         |
| `/register/`                     | User Registration           |
| `/login/`                        | User Login                  |
| `/logout/`                       | Logout                      |
| `/restaurants/`                  | Browse All Restaurants      |
| `/restaurant/<id>/menu/`         | Menu for a Restaurant       |
| `/cart/`                         | Shopping Cart               |
| `/place-order/`                  | Submit Order (POST only)    |
| `/order/<id>/confirmation/`      | Order Confirmation Page     |
| `/my-orders/`                    | My Order History            |
| `/admin/`                        | Django Admin Panel          |

---

## 🗄️ Database Models Explained

### Restaurant
Stores info about each eatery:
- `name` — Restaurant name (e.g., "Sharma Dhaba")
- `location` — Address or landmark
- `contact_number` — Phone number for order confirmation
- `description` — Short blurb
- `cuisine_type` — e.g., North Indian, South Indian, Fast Food
- `is_open` — Toggle to show/hide from listings

### MenuItem
Each item on a restaurant's menu:
- `restaurant` — FK to Restaurant
- `name`, `description`, `price`
- `category` — Veg / Non-Veg / Beverage / Dessert
- `is_available` — Hide sold-out items

### Order
A placed order from a user:
- `user` — FK to Django's built-in User
- `restaurant` — FK to Restaurant
- `total_price`, `status`, `delivery_address`, `phone_number`
- `special_instructions` — Optional notes
- `created_at` — Auto timestamp

### OrderItem
Line items inside an order (many-to-one with Order):
- `order`, `menu_item`, `quantity`
- `subtotal` — Computed property (price × qty)

---

## 🔑 How the Cart Works

The cart is **session-based** — no database writes until checkout.

- Items are stored in `request.session["cart"]` as a Python dict.
- Structure: `{"restaurant_id": 1, "items": {"5": {"name": "Dosa", "price": 70.0, "qty": 2}}}`
- Adding items uses **AJAX (fetch API)** so the page doesn't reload.
- A toast notification confirms each add.
- On checkout, OrderItem records are written to the DB and the session cart is cleared.
- Only items from **one restaurant** can be in the cart at a time.

---

## 🛠️ Adding Restaurants via Admin Panel

1. Go to `http://127.0.0.1:8000/admin/`
2. Login with your superuser credentials
3. Click **Restaurants → Add Restaurant**
4. Fill in name, location, phone, cuisine type
5. Scroll down to add **Menu Items** inline
6. Save

Your new restaurant will appear on the site immediately.

---

## 💡 Key Design Decisions

| Decision                | Reason                                              |
|-------------------------|-----------------------------------------------------|
| Session cart (no DB)    | Simpler, faster — no partial-order DB clutter       |
| Phone call confirmation | No payment gateway needed — works for local dhabas  |
| SQLite database         | Zero configuration — perfect for college projects   |
| Django templates        | Beginner-friendly, no separate frontend build step  |
| AJAX add-to-cart        | Better UX — no full page reload on each add         |

---

## 🚀 Common Commands Reference

```bash
# Start server
python manage.py runserver

# Create new migrations after editing models.py
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Load sample data
python manage.py loaddata bitebazaar/fixtures/sample_data.json

# Open Django shell (for testing)
python manage.py shell

# Create admin user
python manage.py createsuperuser

# Collect static files (for deployment)
python manage.py collectstatic
```

---

## 🧑‍💻 Tech Stack Summary

| Layer     | Technology                        |
|-----------|-----------------------------------|
| Backend   | Python 3 + Django 4.2             |
| Database  | SQLite (built into Python)        |
| Frontend  | HTML5 + CSS3 + Vanilla JavaScript |
| Fonts     | Google Fonts (Playfair + Nunito)  |
| Auth      | Django built-in auth system       |
| Cart      | Django sessions                   |

---

Made with ❤️ for college food lovers · BiteBazaar
