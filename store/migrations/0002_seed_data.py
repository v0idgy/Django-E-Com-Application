from django.db import migrations
from django.utils.text import slugify


def seed_data(apps, schema_editor):
    Category = apps.get_model("store", "Category")
    Product = apps.get_model("store", "Product")
    Inventory = apps.get_model("store", "Inventory")

    categories = [
        {
            "name": "Electronics",
            "description": "Phones, laptops, and smart devices.",
        },
        {
            "name": "Apparel",
            "description": "Everyday essentials and seasonal styles.",
        },
        {
            "name": "Home",
            "description": "Home goods, kitchen, and decor.",
        },
    ]

    category_map = {}
    for data in categories:
        slug = slugify(data["name"])
        category, _ = Category.objects.get_or_create(
            slug=slug,
            defaults={
                "name": data["name"],
                "description": data["description"],
                "is_active": True,
            },
        )
        category_map[data["name"]] = category

    products = [
        {
            "name": "Smartphone X1",
            "category": "Electronics",
            "price": "699.00",
            "description": "6.4-inch display, 128GB storage, 5G ready.",
            "sku": "ELEC-001",
            "quantity": 50,
        },
        {
            "name": "Noise-Canceling Headphones",
            "category": "Electronics",
            "price": "199.00",
            "description": "Over-ear comfort with 30-hour battery life.",
            "sku": "ELEC-002",
            "quantity": 80,
        },
        {
            "name": "Classic Hoodie",
            "category": "Apparel",
            "price": "49.00",
            "description": "Soft fleece hoodie with relaxed fit.",
            "sku": "APP-101",
            "quantity": 120,
        },
        {
            "name": "Everyday Tee",
            "category": "Apparel",
            "price": "24.00",
            "description": "Lightweight cotton tee for daily wear.",
            "sku": "APP-102",
            "quantity": 150,
        },
        {
            "name": "Ceramic Dinner Set",
            "category": "Home",
            "price": "89.00",
            "description": "12-piece set in a matte finish.",
            "sku": "HOME-201",
            "quantity": 40,
        },
        {
            "name": "Desk Lamp",
            "category": "Home",
            "price": "39.00",
            "description": "Adjustable LED lamp with warm light.",
            "sku": "HOME-202",
            "quantity": 60,
        },
    ]

    for data in products:
        category = category_map[data["category"]]
        slug = slugify(data["name"])
        product, _ = Product.objects.get_or_create(
            slug=slug,
            defaults={
                "name": data["name"],
                "category": category,
                "description": data["description"],
                "price": data["price"],
                "is_active": True,
            },
        )
        Inventory.objects.get_or_create(
            product=product,
            defaults={
                "sku": data["sku"],
                "quantity": data["quantity"],
                "reserved": 0,
            },
        )


def unseed_data(apps, schema_editor):
    Category = apps.get_model("store", "Category")
    Product = apps.get_model("store", "Product")
    Inventory = apps.get_model("store", "Inventory")

    Inventory.objects.all().delete()
    Product.objects.all().delete()
    Category.objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [
        ("store", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(seed_data, unseed_data),
    ]
