from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
from .views import signup_view


urlpatterns = [
    path('', views.product_list, name='product_list'),
    path("product/<slug:slug>/<int:pk>/", views.product_detail, name="product_detail"),

   # Cart URLs (DB cart)
    path("cart/", views.view_cart, name="view_cart"),   # ✅ use DB cart view
    path("add-to-cart/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("remove-from-cart/<int:item_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("cart/update/<int:item_id>/", views.update_cart_quantity, name="update_cart_quantity"),

    # Checkout + Orders
    # urls.py
    path('checkout/', views.checkout, name='checkout'),
    path('order-success/', views.order_success, name='order_success'),
    path("my-orders/", views.my_orders, name="my_orders"),
   

    # Auth
    path("signup/", signup_view, name="signup"),
    path("login/", auth_views.LoginView.as_view(template_name="store/login.html"), name="login"),
    path("logout/", views.custom_logout, name="logout"),
]
