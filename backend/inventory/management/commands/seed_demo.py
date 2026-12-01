import os
from decimal import Decimal
from django.core.management.base import BaseCommand

from accounts.models import User
from inventory.models import Product


class Command(BaseCommand):
    help = "Seed demo Admin/Staff users and sample inventory products."

    def handle(self, *args, **options):
        admin_password = os.getenv("DEMO_ADMIN_PASSWORD", "admin123")
        staff_password = os.getenv("DEMO_STAFF_PASSWORD", "staff123")

        admin_user, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@smartinvoice.local",
                "role": User.Role.ADMIN,
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin_user.set_password(admin_password)
            admin_user.save()

        staff_user, created = User.objects.get_or_create(
            username="staff",
            defaults={
                "email": "staff@smartinvoice.local",
                "role": User.Role.STAFF,
            },
        )
        if created:
            staff_user.set_password(staff_password)
            staff_user.save()

        sample_products = [
            {
                "sku": "SKU-101",
                "name": "Mechanical Keyboard",
                "description": "Wireless RGB mechanical keyboard",
                "category": "Peripherals",
                "price": Decimal("89.99"),
                "stock_quantity": 24,
                "low_stock_threshold": 8,
            },
            {
                "sku": "SKU-102",
                "name": "4K USB-C Monitor",
                "description": "27-inch IPS UHD display",
                "category": "Displays",
                "price": Decimal("349.00"),
                "stock_quantity": 5,
                "low_stock_threshold": 8,
            },
            {
                "sku": "SKU-103",
                "name": "Ergonomic Wireless Mouse",
                "description": "Vertical Bluetooth optical mouse",
                "category": "Peripherals",
                "price": Decimal("45.50"),
                "stock_quantity": 40,
                "low_stock_threshold": 10,
            },
            {
                "sku": "SKU-104",
                "name": "USB-C 7-in-1 Hub",
                "description": "HDMI, SD card, and PD pass-through",
                "category": "Accessories",
                "price": Decimal("34.99"),
                "stock_quantity": 3,
                "low_stock_threshold": 10,
            },
            {
                "sku": "SKU-105",
                "name": "Noise-Canceling Headset",
                "description": "Over-ear ANC office headset",
                "category": "Audio",
                "price": Decimal("129.00"),
                "stock_quantity": 14,
                "low_stock_threshold": 5,
            },
        ]

        for item in sample_products:
            Product.objects.get_or_create(sku=item["sku"], defaults=item)

        self.stdout.write(self.style.SUCCESS("Demo data seeded successfully."))
