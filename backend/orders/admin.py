from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("product", "product_name", "unit_price", "quantity", "line_total")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "customer_name", "total_amount", "status", "created_by", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("invoice_number", "customer_name", "customer_email")
    inlines = [OrderItemInline]
