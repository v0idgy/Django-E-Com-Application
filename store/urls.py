from django.urls import path

from . import views

app_name = "store"

urlpatterns = [
    path("", views.ProductListView.as_view(), name="product_list"),
    path("signup/", views.signup, name="signup"),
    path("category/<slug:category_slug>/", views.ProductListView.as_view(), name="category_products"),
    path("products/<slug:slug>/", views.ProductDetailView.as_view(), name="product_detail"),
    path("cart/", views.CartDetailView.as_view(), name="cart"),
    path("cart/add/<int:product_id>/", views.add_to_cart, name="add_to_cart"),
    path("cart/remove/<int:product_id>/", views.remove_from_cart, name="remove_from_cart"),
    path("checkout/", views.CheckoutView.as_view(), name="checkout"),
    path("checkout/success/<int:order_id>/", views.CheckoutSuccessView.as_view(), name="checkout_success"),
]
