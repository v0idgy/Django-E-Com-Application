from django.urls import path
from rest_framework.routers import DefaultRouter

from .api_views import (
    CartAPIView,
    CartItemAPIView,
    CategoryViewSet,
    CheckoutAPIView,
    GuestCheckoutAPIView,
    OrderViewSet,
    ProductViewSet,
)

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"products", ProductViewSet, basename="product")
router.register(r"orders", OrderViewSet, basename="order")

urlpatterns = [
    path("cart/", CartAPIView.as_view(), name="cart"),
    path("cart/items/", CartItemAPIView.as_view(), name="cart_items"),
    path("cart/items/<int:item_id>/", CartItemAPIView.as_view(), name="cart_item_delete"),
    path("checkout/", CheckoutAPIView.as_view(), name="checkout"),
    path("checkout/guest/", GuestCheckoutAPIView.as_view(), name="checkout_guest"),
]
urlpatterns += router.urls
