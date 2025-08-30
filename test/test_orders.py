from decimal import Decimal
import pytest
from apps.core.models import Customer
from apps.finance.models import Wallet
from apps.orders.models import Product, Order, OrderItem

@pytest.mark.django_db
def test_order_totals_and_discount():
    c = Customer.objects.create(name="O", email="o@example.com")
    w = Wallet.objects.create(owner=c)
    p1 = Product.objects.create(name="A", list_price=Decimal("10.00"))
    p2 = Product.objects.create(name="B", list_price=Decimal("5.00"))
    order = Order.objects.create(customer=c, wallet=w, discount=Decimal("3.00"))
    OrderItem.objects.create(order=order, product=p1, quantity=2, unit_price=p1.list_price)
    OrderItem.objects.create(order=order, product=p2, quantity=1, unit_price=p2.list_price)
    assert order.subtotal() == Decimal("25.00")
    assert order.total() == Decimal("22.00")
