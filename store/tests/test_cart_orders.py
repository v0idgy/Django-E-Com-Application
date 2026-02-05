from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from store.models import Category, Inventory, Order, Product

SQLITE_DB = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}


@override_settings(DATABASES=SQLITE_DB)
class CartAndOrderAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.category = Category.objects.create(name="Test", slug="test", is_active=True)
        self.product = Product.objects.create(
            category=self.category,
            name="Sample Product",
            slug="sample-product",
            description="Sample",
            price=Decimal("25.00"),
            is_active=True,
        )
        Inventory.objects.create(product=self.product, sku="SKU-1", quantity=10, reserved=0)

    def test_cart_item_add_update_and_clear(self):
        add_resp = self.client.post(
            "/api/cart/items/",
            {"product_id": self.product.id, "quantity": 2},
            format="json",
        )
        self.assertEqual(add_resp.status_code, 201)
        self.assertEqual(add_resp.data["total_items"], 2)
        self.assertEqual(Decimal(add_resp.data["subtotal"]), Decimal("50.00"))

        item_id = add_resp.data["items"][0]["id"]
        patch_resp = self.client.patch(
            f"/api/cart/items/{item_id}/",
            {"quantity": 3},
            format="json",
        )
        self.assertEqual(patch_resp.status_code, 200)
        self.assertEqual(patch_resp.data["total_items"], 3)
        self.assertEqual(Decimal(patch_resp.data["subtotal"]), Decimal("75.00"))

        clear_resp = self.client.delete("/api/cart/")
        self.assertEqual(clear_resp.status_code, 200)
        self.assertEqual(clear_resp.data["total_items"], 0)

    def test_authenticated_checkout_creates_order(self):
        user = get_user_model().objects.create_user(username="buyer", password="pass1234")
        self.client.force_authenticate(user=user)

        self.client.post(
            "/api/cart/items/",
            {"product_id": self.product.id, "quantity": 2},
            format="json",
        )

        checkout_resp = self.client.post("/api/checkout/", {}, format="json")
        self.assertEqual(checkout_resp.status_code, 201)
        self.assertEqual(checkout_resp.data["status"], "pending")
        self.assertIsNone(checkout_resp.data["guest_email"])

        order = Order.objects.get(id=checkout_resp.data["id"])
        self.assertEqual(order.user, user)
        self.assertEqual(order.subtotal_amount, Decimal("50.00"))
        self.assertEqual(order.tax_amount, Decimal("3.50"))
        self.assertEqual(order.total_amount, Decimal("53.50"))

        self.product.inventory.refresh_from_db()
        self.assertEqual(self.product.inventory.reserved, 2)

    def test_guest_checkout_with_email(self):
        self.client.post(
            "/api/cart/items/",
            {"product_id": self.product.id, "quantity": 1},
            format="json",
        )

        checkout_resp = self.client.post(
            "/api/checkout/guest/",
            {"email": "guest@example.com"},
            format="json",
        )
        self.assertEqual(checkout_resp.status_code, 201)
        self.assertEqual(checkout_resp.data["guest_email"], "guest@example.com")

        order = Order.objects.get(id=checkout_resp.data["id"])
        self.assertIsNone(order.user)
        self.assertEqual(order.guest_email, "guest@example.com")
