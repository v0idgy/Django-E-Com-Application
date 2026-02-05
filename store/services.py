from decimal import Decimal
from django.db import transaction
from django.utils import timezone

from .models import Cart, CartItem, Inventory, Order, OrderItem, Product

TAX_RATE = Decimal("0.07")


def get_or_create_cart(*, user, session_key: str | None) -> Cart:
    if user and user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=user)
        if session_key and cart.session_key != session_key:
            cart.session_key = session_key
            cart.save(update_fields=["session_key"])
        return cart

    if not session_key:
        raise ValueError("Session key required for anonymous carts")
    cart, _ = Cart.objects.get_or_create(session_key=session_key)
    return cart


def add_product_to_cart(cart: Cart, product: Product, quantity: int = 1) -> CartItem:
    if quantity < 1:
        raise ValueError("Quantity must be at least 1")

    item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        defaults={"quantity": quantity, "unit_price": product.price},
    )
    if not created:
        item.quantity += quantity
        item.unit_price = product.price
        item.save(update_fields=["quantity", "unit_price"])
    return item


def remove_product_from_cart(cart: Cart, product: Product) -> None:
    CartItem.objects.filter(cart=cart, product=product).delete()


def calculate_order_totals(order: Order) -> None:
    order.recalc_totals()
    order.tax_amount = (order.subtotal_amount * TAX_RATE).quantize(Decimal("0.01"))
    order.total_amount = max(
        Decimal("0.00"),
        order.subtotal_amount + order.tax_amount - order.discount_amount,
    )


def create_order_from_cart(cart: Cart, user, guest_email: str | None = None) -> Order:
    with transaction.atomic():
        order = Order.objects.create(user=user or None, guest_email=guest_email)

        for item in cart.items.select_related("product"):
            inventory = (
                Inventory.objects.select_for_update()
                .filter(product=item.product)
                .first()
            )
            if not inventory or inventory.available_quantity < item.quantity:
                raise ValueError(f"Insufficient stock for {item.product.name}")

            inventory.reserved += item.quantity
            inventory.save(update_fields=["reserved", "updated_at"])

            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                unit_price=item.unit_price,
                line_total=item.line_total,
            )

        calculate_order_totals(order)
        order.updated_at = timezone.now()
        order.save(update_fields=[
            "subtotal_amount",
            "tax_amount",
            "discount_amount",
            "total_amount",
            "updated_at",
        ])

        cart.items.all().delete()
        return order
