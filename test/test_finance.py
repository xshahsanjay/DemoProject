from decimal import Decimal
import pytest
from apps.core.models import Customer
from apps.finance.models import Wallet, LedgerEntry
from apps.finance.services import post_transaction

@pytest.mark.django_db
def test_posting_and_balance_updates():
    c = Customer.objects.create(name="T", email="t@example.com")
    w = Wallet.objects.create(owner=c)
    res1 = post_transaction(wallet=w, amount=Decimal("100.00"), reference="seed")
    assert res1["ok"] and res1["code"] == "posted"
    res2 = post_transaction(wallet=w, amount=Decimal("-25.00"), reference="buy")
    assert res2["ok"]
    w.refresh_from_db()
    assert w.balance == Decimal("75.00")
    assert LedgerEntry.objects.filter(wallet=w).count() == 2

@pytest.mark.django_db
def test_reject_negative_balance():
    c = Customer.objects.create(name="N", email="n@example.com")
    w = Wallet.objects.create(owner=c)
    res = post_transaction(wallet=w, amount=Decimal("-1.00"), reference="bad")
    assert not res["ok"]
    w.refresh_from_db()
    assert w.balance == Decimal("0.00")
