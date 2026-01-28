# Simple E-Commerce with AI Recommendations

A streamlined, efficient e-commerce platform with machine learning-powered product recommendations.

## Features

✅ **User Authentication** - Register, login, user profiles
✅ **Product Catalog** - Browse products with search and filters
✅ **Shopping Cart** - Add/remove products, view totals
✅ **Product Reviews** - Rate and review products
✅ **AI Recommendations** - Three recommendation algorithms:
   - Collaborative Filtering (based on similar users)
   - Content-Based Filtering (based on product features)
   - Hybrid Approach (combines both methods)
✅ **User Tracking** - Automatically tracks views, cart additions, purchases
✅ **Clean UI** - Responsive Bootstrap design
✅ **Admin Panel** - Full Django admin for management

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Setup Database

```bash
python manage.py migrate
python manage.py createsuperuser  # Create admin account
python manage.py create_sample_data  # Load sample data
```

### 3. Run Server

```bash
python manage.py runserver
```

Visit: http://localhost:8000

### 4. Login

**Test Users:**
- Username: `user1` | Password: `test123`
- Username: `user2` | Password: `test123`
- Username: `user3` | Password: `test123`

**Admin:** Use credentials you created with `createsuperuser`

## Project Structure

```
simple_ecommerce/
├── config/                  # Project settings
│   ├── settings.py         # Django configuration
│   └── urls.py            # URL routing
├── shop/                   # Main app
│   ├── models.py          # Database models (6 models)
│   ├── views.py           # View logic
│   ├── recommendations.py # ML recommendation engine
│   ├── admin.py           # Admin configuration
│   └── management/
│       └── commands/
│           └── create_sample_data.py
├── templates/             # HTML templates
│   ├── base.html
│   ├── home.html
│   ├── product_list.html
│   ├── product_detail.html
│   ├── cart.html
│   └── recommendations.html
├── manage.py
└── requirements.txt
```

## Database Models

1. **Category** - Product categories
2. **Product** - Products with name, price, description, stock
3. **Interaction** - User-product interactions (view/cart/purchase)
4. **Review** - Product reviews and ratings
5. **Cart** - Shopping carts
6. **CartItem** - Items in cart with quantities

## Recommendation Algorithms

### Collaborative Filtering
- Builds user-item interaction matrix
- Finds similar users using cosine similarity
- Recommends products liked by similar users
- Weights: view=1, cart=3, purchase=10

### Content-Based Filtering
- Uses TF-IDF vectorization on product features
- Analyzes product name, description, category
- Finds similar products using cosine similarity
- Recommends based on user's interaction history

### Hybrid Approach
- Combines both algorithms
- Interleaves results for diversity
- Falls back to popular products when needed

## Usage Examples

### View Recommendations

Navigate to http://localhost:8000/recommendations/ after logging in

### Add Products to Cart

1. Browse products at http://localhost:8000/products/
2. Click "Add to Cart" on any product
3. View cart at http://localhost:8000/cart/

### Leave Reviews

1. Visit any product detail page
2. Scroll to the review section
3. Select rating and write comment
4. Submit

### Search and Filter

- Use search box in navigation
- Filter by category, price range on product list page

## Admin Panel

Access at http://localhost:8000/admin/

Manage:
- Categories
- Products
- Users
- Interactions
- Reviews
- Carts

## How Recommendations Work

1. **User browses products** → System tracks interactions
2. **User adds to cart/purchases** → Weighted more heavily
3. **Algorithms analyze** → Find patterns in user behavior and product features
4. **Recommendations generated** → Displayed on home page and recommendations page
5. **Continuous improvement** → More interactions = better recommendations

## Efficiency Features

- Minimal dependencies (only 6 packages)
- Efficient queries with select_related
- Lightweight recommendation engine
- Simple, clean codebase
- SQLite for easy setup
- No external services required

## Customization

### Add More Products

```bash
python manage.py shell
```

```python
from shop.models import Category, Product

cat = Category.objects.get(name='Electronics')
Product.objects.create(
    name='New Product',
    category=cat,
    description='Product description',
    price=99.99,
    stock=50
)
```

### Adjust Recommendation Weights

Edit `shop/recommendations.py`:

```python
self.interaction_weights = {
    'view': 1,      # Change these values
    'cart': 3,
    'purchase': 10
}
```

## Security Notes

⚠️ **For Production:**
- Change `SECRET_KEY` in settings.py
- Set `DEBUG = False`
- Use PostgreSQL instead of SQLite
- Add HTTPS
- Configure ALLOWED_HOSTS
- Use environment variables for secrets

## Testing

Browse products, add to cart, make "purchases" (tracked as interactions), then check:
- Recommendations page shows personalized suggestions
- Similar products on product detail pages
- Home page shows "Recommended For You" section

## Deployment

### Heroku

```bash
# Add to requirements.txt:
# gunicorn

# Create Procfile:
web: gunicorn config.wsgi

# Deploy:
heroku create
git push heroku main
heroku run python manage.py migrate
heroku run python manage.py createsuperuser
```

### Traditional Server

```bash
# Install dependencies
pip install gunicorn

# Collect static files
python manage.py collectstatic

# Run with gunicorn
gunicorn config.wsgi:application
```

## Troubleshooting

**Error: No module named 'shop'**
- Make sure you're in the project directory
- Check that `shop/__init__.py` exists

**Recommendations not showing:**
- Make sure you're logged in
- Browse and interact with products first
- Check that sample data was created

**Admin CSS not loading:**
- Run `python manage.py collectstatic`
- Ensure DEBUG=True for development

## License

MIT License - Free to use and modify

## Support

For issues or questions, review the code comments or Django documentation.

---

**Built with:** Django 4.2, Scikit-learn, Pandas, NumPy, Bootstrap 5

**Focus:** Simplicity, Efficiency, Clean Code
