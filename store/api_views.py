from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from rest_framework import status, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Category, Order, Product
from .serializers import CartSerializer, CategorySerializer, OrderSerializer, ProductSerializer
from .services import add_product_to_cart, create_order_from_cart, get_or_create_cart


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer


class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Product.objects.select_related("category").filter(is_active=True)
    serializer_class = ProductSerializer


class CartAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        cart = _get_cart(request)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    def delete(self, request):
        cart = _get_cart(request)
        cart.items.all().delete()
        serializer = CartSerializer(cart)
        return Response(serializer.data)


class CartItemAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        cart = _get_cart(request)
        product_id = request.data.get("product_id")
        try:
            quantity = int(request.data.get("quantity", 1))
        except (TypeError, ValueError):
            return Response({"detail": "quantity must be an integer"}, status=status.HTTP_400_BAD_REQUEST)
        if not product_id:
            return Response({"detail": "product_id is required"}, status=status.HTTP_400_BAD_REQUEST)

        product = Product.objects.filter(pk=product_id, is_active=True).first()
        if not product:
            return Response({"detail": "Product not found"}, status=status.HTTP_404_NOT_FOUND)

        try:
            add_product_to_cart(cart, product, quantity=quantity)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        serializer = CartSerializer(cart)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def delete(self, request, item_id: int):
        cart = _get_cart(request)
        deleted, _ = cart.items.filter(id=item_id).delete()
        if not deleted:
            return Response({"detail": "Item not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = CartSerializer(cart)
        return Response(serializer.data)

    def patch(self, request, item_id: int):
        cart = _get_cart(request)
        try:
            quantity = int(request.data.get("quantity"))
        except (TypeError, ValueError):
            return Response({"detail": "quantity must be an integer"}, status=status.HTTP_400_BAD_REQUEST)
        if quantity < 1:
            return Response({"detail": "quantity must be at least 1"}, status=status.HTTP_400_BAD_REQUEST)

        item = cart.items.filter(id=item_id).select_related("product").first()
        if not item:
            return Response({"detail": "Item not found"}, status=status.HTTP_404_NOT_FOUND)

        item.quantity = quantity
        item.unit_price = item.product.price
        item.save(update_fields=["quantity", "unit_price"])
        serializer = CartSerializer(cart)
        return Response(serializer.data)


class CheckoutAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        cart = _get_cart(request)
        if not cart.items.exists():
            return Response({"detail": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            order = create_order_from_cart(cart, request.user)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


class OrderViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Order.objects.prefetch_related("items__product__category").filter(user=self.request.user)


def _get_cart(request):
    if request.session.session_key is None:
        request.session.save()
    return get_or_create_cart(user=request.user, session_key=request.session.session_key)


class GuestCheckoutAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        if not email:
            return Response({"detail": "email is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            validate_email(email)
        except ValidationError:
            return Response({"detail": "email is invalid"}, status=status.HTTP_400_BAD_REQUEST)

        cart = _get_cart(request)
        if not cart.items.exists():
            return Response({"detail": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            order = create_order_from_cart(cart, user=None, guest_email=email)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        serializer = OrderSerializer(order)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
