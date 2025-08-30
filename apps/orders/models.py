from decimal import Decimal
from django.db import models
from apps.core.models import Customer
from apps.finance.models import Wallet

class Product(models.Model):
    """
    Simple catalog item used by order lines.
    """
    name = models.CharField(max_length=120, unique=True)
    category = models.CharField(max_length=120, blank=True)
    list_price = models.DecimalField(max_digits=12, decimal_places=2)
    active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name

class Order(models.Model):

    """
    Commercial document that groups line items.
    Connected to a wallet to allow settlement through the finance service.
    """
    PENDING = "PENDING"
    PAID = "PAID"
    REFUNDED = "REFUNDED"
    STATUSES = ((PENDING, "Pending"), (PAID, "Paid"), (REFUNDED, "Refunded"))

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="orders")
    wallet = models.ForeignKey(Wallet, null=True, blank=True, on_delete=models.SET_NULL, help_text="Customer wallet to settle this order")
    status = models.CharField(max_length=12, choices=STATUSES, default=PENDING)
    discount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def subtotal(self) -> Decimal:
        """
        Sum of line totals before discount.
        """
        total = Decimal("0.00")
        for item in self.items.all():
            total += item.quantity * item.unit_price
        return total

    def total(self) -> Decimal:
        """
        Subtotal minus discount with a floor at zero.
        """
        res = self.subtotal() - self.discount
        return res if res > 0 else Decimal("0.00")

    def __str__(self) -> str:
        return f"Order {self.id} {self.customer.name}"

class OrderItem(models.Model):

    """
    Line item for an order.
    Stores the unit price snapshot to preserve history even if product price changes.
    """


    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, help_text="Snapshot of price at the time of order")

    def line_total(self) -> Decimal:
        return self.quantity * self.unit_price

    def save(self, *args, **kwargs):
        """
        Default unit price from product when not provided.
        This keeps entry quick in the admin.
        """
        if not self.unit_price and self.product:
            self.unit_price = self.product.list_price
        super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"{self.product.name} x {self.quantity}"
