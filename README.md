# Simple E-Commerce with AI Recommendations

A lightweight Django e-commerce platform with built-in machine learning recommendations.  
Designed for learning, experimentation, and rapid prototyping.

---

## Overview

This project demonstrates how a clean Django backend can power a small e-commerce system with AI-driven product recommendations.

It includes:

- User authentication
- Product catalog with search & filters
- Shopping cart system
- Reviews & ratings
- Interaction tracking
- ML-based recommendation engine

Everything runs locally with minimal dependencies.

---

## Features

- User registration & login
- Product browsing with filters
- Shopping cart management
- Product reviews
- Automatic user interaction tracking
- Admin dashboard
- Three recommendation systems:
  - Collaborative filtering (similar users)
  - Content-based filtering (similar products)
  - Hybrid recommendations

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup database

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py create_sample_data
```

### 3. Run the server

```bash
python manage.py runserver
```

Visit:

```
http://localhost:8000
```

---

## Test Accounts

```
user1 / test123
user2 / test123
user3 / test123
```

Admin login uses the credentials you created.

---

## Project Structure

```
simple_ecommerce/
├── config/          # Django configuration
├── shop/            # Core app (models, views, ML engine)
├── templates/       # UI templates
├── manage.py
└── requirements.txt
```

---

## Database Models

- Category — product grouping
- Product — item data
- Interaction — user activity tracking
- Review — ratings & comments
- Cart — user cart
- CartItem — cart contents

---

## Recommendation Engine

### Collaborative Filtering
Finds similar users and suggests products based on interaction patterns.

### Content-Based Filtering
Matches products using text similarity (TF-IDF).

### Hybrid Model
Combines both approaches for better diversity.

Interaction weights:

```
view = 1
cart = 3
purchase = 10
```

More activity → better recommendations.

---

## Using the App

- Browse products → `/products/`
- View cart → `/cart/`
- Recommendations → `/recommendations/`
- Admin panel → `/admin/`

User activity is automatically tracked to improve suggestions.

---

## Customization

Add products via shell:

```python
from shop.models import Category, Product

cat = Category.objects.get(name="Electronics")
Product.objects.create(
    name="New Product",
    category=cat,
    description="Description",
    price=99.99,
    stock=50
)
```

Adjust recommendation weights in:

```
shop/recommendations.py
```

---

## Deployment Notes

For production:

- Disable DEBUG
- Secure SECRET_KEY
- Use PostgreSQL
- Enable HTTPS
- Configure ALLOWED_HOSTS
