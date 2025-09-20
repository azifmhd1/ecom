from django.shortcuts import render, get_object_or_404
from .models import Product, Category
from django.contrib.auth import logout



# All products listing
def product_list(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    return render(request, "store/product_list.html", {
        "products": products,
        "categories": categories
    })

# Single product detail
def product_detail(request, slug, pk):
    product = get_object_or_404(Product, slug=slug, pk=pk)
    return render(request, "store/product_detail.html", {"product": product})


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Product, CartItem, Cart
from .forms import CheckoutForm
from .models import Order, OrderItem
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Cart, Order, OrderItem
from .forms import CheckoutForm

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")
    return render(request, "store/my_orders.html", {"orders": orders})

from django.contrib.auth import login
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import views as auth_views
from .forms import SignUpForm
from django.contrib.auth.forms import UserCreationForm

# ✅ Signup View
from .forms import CustomUserCreationForm


def signup_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("product_list")
    else:
        form = CustomUserCreationForm()
    return render(request, "store/signup.html", {"form": form})


from django.db.models import Q

def product_list(request):
    products = Product.objects.all()
    categories = Category.objects.all()

    # ✅ Category filter
    category_id = request.GET.get("category")
    if category_id:
        products = products.filter(category_id=category_id)

   # ✅ Search filter
    query = request.GET.get("q")
    if query:
        products = products.filter(
        Q(name__icontains=query)
        )


    # ✅ Price filter
    min_price = request.GET.get("min_price")
    max_price = request.GET.get("max_price")

    if min_price:
        products = products.filter(price__gte=min_price)
    if max_price:
        products = products.filter(price__lte=max_price)

    # ✅ Sorting
    sort_by = request.GET.get("sort")
    if sort_by == "low_high":
        products = products.order_by("price")  # Ascending
    elif sort_by == "high_low":
        products = products.order_by("-price")  # Descending
    elif sort_by == "newest":
        products = products.order_by("-created_at")  # Newest first

    return render(request, "store/product_list.html", {
        "products": products,
        "categories": categories
    })

from django.shortcuts import render

def custom_logout(request):
    logout(request)
    return redirect("product_list")

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)

    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
    cart_item.save()

    return redirect("view_cart")


def view_cart(request):
    if request.user.is_authenticated:
        # Get or create the cart for the logged-in user
        cart, created = Cart.objects.get_or_create(user=request.user)
        
        # Get all items in this cart
        cart_items = CartItem.objects.filter(cart=cart)
        
        # Calculate total price
        total_price = sum(item.product.price * item.quantity for item in cart_items)
        
        context = {
            'cart_items': cart_items,
            'total_price': total_price
        }
        return render(request, 'store/cart.html', context)
    else:
        # User is not logged in
        return render(request, 'store/cart.html', {'cart_items': [], 'total_price': 0})


@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id)
    item.delete()
    return redirect("view_cart")


from django.shortcuts import render, redirect
from .models import CartItem, Order

# views.py
from .models import Cart, CartItem, Order

def checkout(request):
    # Get user's cart
    cart = Cart.objects.filter(user=request.user).first()
    if not cart:
        return redirect('product_list')

    items = CartItem.objects.filter(cart=cart)
    if not items.exists():
        return redirect('product_list')

    if request.method == "POST":
        # Get form values
        name = request.POST.get("name")
        address = request.POST.get("address")
        phone = request.POST.get("phone")

        # Calculate total
        total = sum([item.sub_total for item in items])

        # Create order
        order = Order.objects.create(
            user=request.user,
            total=total,
            shipping_name=name,
            shipping_address=address,
            shipping_phone=phone
        )

        # Create order items
        for item in items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )

        # Clear cart
        items.delete()

        return redirect("order_success")  # success page

    # GET request → show checkout.html
    return render(request, "store/checkout.html", {"items": items})
def order_success(request):
    return render(request, 'store/order_success.html')

from django.shortcuts import redirect, get_object_or_404
from .models import CartItem

def update_cart_quantity(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "increase":
            cart_item.quantity += 1
            cart_item.save()
        elif action == "decrease":
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
            else:
                cart_item.delete()  # qty 0 aanel remove

    return redirect("view_cart")   # ✅ Correct name

from django.shortcuts import render, get_object_or_404
from .models import Product

def product_detail(request, slug, pk):
    product = get_object_or_404(Product, slug=slug, pk=pk)
    images = product.images.all()
    reviews = product.reviews.all()
    avg_rating = product.average_rating()

    context = {
        "product": product,
        "images": images,
        "reviews": reviews,
        "avg_rating": avg_rating,
    }
    return render(request, "store/product_detail.html", context)