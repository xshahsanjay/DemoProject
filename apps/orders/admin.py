from django.contrib import admin, messages
from django.utils.safestring import mark_safe
from .models import Order, OrderItem, Product
from .forms import OrderForm
from apps.finance.services import post_transaction

class OrderItemInline(admin.TabularInline):
    """
    Inline line items with computed line totals.
    """
    model = OrderItem
    extra = 1
    autocomplete_fields = ("product",)
    fields = ("product", "quantity", "unit_price", "computed_line_total")
    readonly_fields = ("computed_line_total",)

    def computed_line_total(self, obj):
        if obj.pk:
            return f"{obj.line_total():.2f}"
        return "0.00"
    computed_line_total.short_description = "Line total"

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    """
    Simple product list with filters for quick admin management.
    """

    list_display = ("name", "category", "list_price", "active")
    list_filter = ("active", "category")
    search_fields = ("name", "category")

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Rich list view that demonstrates advanced admin features.
    Includes badges, computed columns, autocompletes, inlines, and actions.
    """
    form = OrderForm
    list_display = ("id", "customer", "status_badge", "computed_subtotal", "discount", "computed_total", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("customer__name",)
    autocomplete_fields = ("customer", "wallet")
    inlines = [OrderItemInline]
    actions = ("mark_as_paid", "issue_refund")

    def status_badge(self, obj):
        """
        Colored badge helps operators scan status quickly.
        """
        color = {"PENDING": "#d97706", "PAID": "#16a34a", "REFUNDED": "#2563eb"}.get(obj.status, "#374151")
        return mark_safe(f"<span style='padding:2px 6px;border-radius:6px;background:{color};color:white'>{obj.status}</span>")
    status_badge.short_description = "Status"

    def computed_subtotal(self, obj):
        return f"{obj.subtotal():.2f}"
    computed_subtotal.short_description = "Subtotal"

    def computed_total(self, obj):
        return f"{obj.total():.2f}"
    computed_total.short_description = "Total"

    def mark_as_paid(self, request, queryset):
        """
        Posts a debit for each selected order and flips status to paid.
        """
        success = 0
        failed = 0
        for order in queryset:
            if order.status == Order.PAID:
                continue
            total = order.total()
            if total <= 0 or not order.wallet:
                failed += 1
                continue
            amount = -order.total()
            res = post_transaction(wallet=order.wallet, amount=amount, reference=f"order {order.id}")
            if res.get("ok"):
                order.status = Order.PAID
                order.save(update_fields=["status"])
                success += 1
            else:
                self.message_user(request, f"Order {order.id} could not be paid  {res.get('code')}", level=messages.ERROR)
                failed += 1
        self.message_user(request, f"Marked paid  success {success}  failed {failed}")
    mark_as_paid.short_description = "Mark selected orders as paid and debit wallet"

    def issue_refund(self, request, queryset):
        """
        Posts a credit for each paid order and flips status to refunded.
        """
        count = 0
        for order in queryset:
            if order.status != Order.PAID or not order.wallet:
                continue
            amount = order.total()
            res = post_transaction(wallet=order.wallet, amount=amount, reference=f"refund order {order.id}")
            if res.get("ok"):
                order.status = Order.REFUNDED
                order.save(update_fields=["status"])
                count += 1
        self.message_user(request, f"Issued refunds for {count} order(s)")
    issue_refund.short_description = "Refund selected paid orders"
