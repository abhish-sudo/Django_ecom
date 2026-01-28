"""Simple views for e-commerce with recommendations."""
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.db.models import Q, Avg
from django.contrib import messages
from .models import Product, Category, Cart, CartItem, Interaction, Review
from .recommendations import RecommendationEngine


# ============== Authentication ==============

def register(request):
    """User registration."""
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Cart.objects.create(user=user)
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    """User login."""
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


# ============== Product Views ==============

def home(request):
    """Home page with featured products and recommendations."""
    featured = Product.objects.filter(stock__gt=0)[:8]
    categories = Category.objects.all()[:6]
    
    recommendations = []
    if request.user.is_authenticated:
        engine = RecommendationEngine()
        recommendations = engine.get_recommendations(request.user.id, n=8)
    
    context = {
        'featured': featured,
        'categories': categories,
        'recommendations': recommendations,
    }
    return render(request, 'home.html', context)


def product_list(request):
    """Product listing with search and filter."""
    products = Product.objects.filter(stock__gt=0)
    
    # Search
    query = request.GET.get('q')
    if query:
        products = products.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )
    
    # Category filter
    category_slug = request.GET.get('category')
    if category_slug:
        products = products.filter(category__slug=category_slug)
    
    # Price filter
    min_price = request.GET.get('min_price')
    max_price = request.GET.get('max_price')
    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)
    
    categories = Category.objects.all()
    
    context = {
        'products': products,
        'categories': categories,
        'query': query,
    }
    return render(request, 'product_list.html', context)


def product_detail(request, slug):
    """Product detail page with recommendations."""
    product = get_object_or_404(Product, slug=slug)
    
    # Track view
    product.view_count += 1
    product.save(update_fields=['view_count'])
    
    if request.user.is_authenticated:
        Interaction.objects.create(
            user=request.user,
            product=product,
            interaction_type='view'
        )
    
    # Get reviews
    reviews = product.reviews.all().select_related('user')
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg'] or 0
    
    # Get similar products (content-based)
    engine = RecommendationEngine()
    similar = []
    if request.user.is_authenticated:
        similar_ids = engine.content_based_filtering(request.user.id, n=4)
        similar = Product.objects.filter(id__in=similar_ids)
    
    context = {
        'product': product,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'similar': similar,
    }
    return render(request, 'product_detail.html', context)


# ============== Cart Views ==============

@login_required
def cart_view(request):
    """View cart."""
    cart, _ = Cart.objects.get_or_create(user=request.user)
    return render(request, 'cart.html', {'cart': cart})


@login_required
def add_to_cart(request, product_id):
    """Add product to cart."""
    product = get_object_or_404(Product, id=product_id)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={'quantity': 1}
    )
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    
    # Track interaction
    Interaction.objects.create(
        user=request.user,
        product=product,
        interaction_type='cart'
    )
    
    messages.success(request, f'{product.name} added to cart!')
    return redirect('cart')


@login_required
def remove_from_cart(request, item_id):
    """Remove item from cart."""
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    item.delete()
    messages.success(request, 'Item removed from cart')
    return redirect('cart')


# ============== Review Views ==============

@login_required
def add_review(request, product_id):
    """Add product review."""
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id)
        rating = int(request.POST.get('rating', 5))
        comment = request.POST.get('comment', '')
        
        Review.objects.update_or_create(
            user=request.user,
            product=product,
            defaults={'rating': rating, 'comment': comment}
        )
        
        messages.success(request, 'Review added successfully!')
        return redirect('product_detail', slug=product.slug)
    
    return redirect('home')


# ============== Recommendation View ==============

@login_required
def recommendations_page(request):
    """Show personalized recommendations."""
    engine = RecommendationEngine()
    
    # Get different types of recommendations
    collaborative = engine.collaborative_filtering(request.user.id, n=10)
    content_based = engine.content_based_filtering(request.user.id, n=10)
    hybrid = engine.hybrid_recommendations(request.user.id, n=10)
    
    context = {
        'collaborative': Product.objects.filter(id__in=collaborative),
        'content_based': Product.objects.filter(id__in=content_based),
        'hybrid': Product.objects.filter(id__in=hybrid),
    }
    return render(request, 'recommendations.html', context)
