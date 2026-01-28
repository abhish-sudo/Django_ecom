"""Management command to create sample data."""
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from shop.models import Category, Product, Cart, Interaction
import random


class Command(BaseCommand):
    help = 'Create sample data for testing'

    def handle(self, *args, **options):
        self.stdout.write('Creating sample data...')
        
        # Create categories
        categories = []
        for name in ['Electronics', 'Books', 'Clothing', 'Home', 'Sports']:
            cat, _ = Category.objects.get_or_create(name=name)
            categories.append(cat)
            self.stdout.write(f'Created category: {name}')
        
        # Create products
        products_data = [
            ('Laptop Pro', 'Electronics', 'High-performance laptop', 999.99),
            ('Smartphone X', 'Electronics', 'Latest smartphone', 699.99),
            ('Wireless Earbuds', 'Electronics', 'Premium audio', 149.99),
            ('Python Guide', 'Books', 'Learn Python programming', 39.99),
            ('Data Science Book', 'Books', 'Master data science', 49.99),
            ('T-Shirt', 'Clothing', 'Cotton t-shirt', 19.99),
            ('Jeans', 'Clothing', 'Denim jeans', 59.99),
            ('Coffee Maker', 'Home', 'Automatic coffee maker', 79.99),
            ('Yoga Mat', 'Sports', 'Premium yoga mat', 29.99),
            ('Running Shoes', 'Sports', 'Comfortable running shoes', 89.99),
        ]
        
        products = []
        for name, cat_name, desc, price in products_data:
            cat = Category.objects.get(name=cat_name)
            prod, _ = Product.objects.get_or_create(
                name=name,
                defaults={
                    'category': cat,
                    'description': desc,
                    'price': price,
                    'stock': random.randint(10, 100)
                }
            )
            products.append(prod)
            self.stdout.write(f'Created product: {name}')
        
        # Create test users
        for i in range(1, 4):
            username = f'user{i}'
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(
                    username=username,
                    email=f'{username}@test.com',
                    password='test123'
                )
                Cart.objects.create(user=user)
                
                # Create random interactions
                for _ in range(random.randint(5, 15)):
                    Interaction.objects.create(
                        user=user,
                        product=random.choice(products),
                        interaction_type=random.choice(['view', 'view', 'cart', 'purchase'])
                    )
                
                self.stdout.write(f'Created user: {username}')
        
        self.stdout.write(self.style.SUCCESS('Sample data created!'))
        self.stdout.write('Test credentials: user1/test123, user2/test123, user3/test123')
