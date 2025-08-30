from decimal import Decimal
from django.db import models
from django.core.validators import MinValueValidator
from apps.core.models import Customer

class Wallet(models.Model):

    """
    Monetary balance for a customer.
    Balance is updated only through the posting service for safety.
    """
    owner = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name="wallets")
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self) -> str:
        return self.owner.name

class LedgerEntry(models.Model):

    """
    Immutable record of each credit or debit.
    Stores the balance after the operation for easy reconciliation.
    """

    CREDIT = "CR"
    DEBIT = "DR"
    ENTRY_TYPES = ((CREDIT, "Credit"), (DEBIT, "Debit"))

    wallet = models.ForeignKey(Wallet, related_name="entries", on_delete=models.CASCADE)
    entry_type = models.CharField(max_length=2, choices=ENTRY_TYPES)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))]
    )
    reference = models.CharField(max_length=120, blank=True)
    balance_after = models.DecimalField(max_digits=12, decimal_places=2)
    metadata = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self) -> str:
        sign = "+" if self.entry_type == self.CREDIT else "-"
        return f"{self.wallet.owner.name} {self.entry_type} {sign}{self.amount}"

class PaymentAttempt(models.Model):

    """
    Stores the outputs of a posting call.
    Mirrors stored procedure outputs with ok code message and balance.
    """
 
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    ok = models.BooleanField(default=False)
    code = models.CharField(max_length=60)
    message = models.CharField(max_length=200, blank=True)
    balance_after = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    entry = models.ForeignKey(LedgerEntry, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
