from __future__ import annotations
from decimal import Decimal
from typing import Any, Dict
from django.db import transaction
from .models import Wallet, LedgerEntry, PaymentAttempt
from apps.core.models import AuditLog

def post_transaction(*, wallet: Wallet, amount: Decimal, reference: str = "", metadata: Dict[str, Any] | None = None) -> Dict[str, Any]:

    """
    Single entry point for all balance changes.
    Uses one database transaction and row level lock to keep updates safe.
    Positive amount credits the wallet. Negative amount debits the wallet.
    Returns a dictionary that includes ok code message new balance and entry id.
    """


    if metadata is None:
        metadata = {}
    if amount == 0:
        res = {"ok": False, "code": "zero_amount", "message": "Amount cannot be zero"}
        PaymentAttempt.objects.create(wallet=wallet, amount=amount, ok=False, code=res["code"], message=res["message"], balance_after=wallet.balance)
        return res

    with transaction.atomic():
        w = Wallet.objects.select_for_update().get(pk=wallet.pk)
        new_balance = w.balance + amount
        if new_balance < 0:
            res = {"ok": False, "code": "insufficient_funds", "message": "Debit would make balance negative", "balance": w.balance}
            PaymentAttempt.objects.create(wallet=w, amount=amount, ok=False, code=res["code"], message=res["message"], balance_after=w.balance)
            return res

        entry_type = LedgerEntry.CREDIT if amount > 0 else LedgerEntry.DEBIT
        entry = LedgerEntry.objects.create(
            wallet=w,
            entry_type=entry_type,
            amount=abs(amount),
            reference=reference,
            balance_after=new_balance,
            metadata=metadata,
        )
        w.balance = new_balance
        w.save(update_fields=["balance", "updated_at"])

        PaymentAttempt.objects.create(wallet=w, amount=amount, ok=True, code="posted", message="Transaction posted", balance_after=new_balance, entry=entry)
        AuditLog.objects.create(actor="system", action="post_transaction", target_model="Wallet", target_id=str(w.pk), message=f"{reference} amount {amount}")

    return {"ok": True, "code": "posted", "message": "Transaction posted", "balance": new_balance, "entry_id": entry.id}
