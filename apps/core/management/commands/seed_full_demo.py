from decimal import Decimal
from django.core.management.base import BaseCommand
from apps.core.models import Customer, DecisionRecord
from apps.finance.models import Wallet
from apps.finance.services import post_transaction
from apps.orders.models import Product, Order, OrderItem
from apps.quality.models import TestRun, LoadTestResult

class Command(BaseCommand):
    """
    Creates a complete demo state in one run.
    This proves end to end behavior without manual steps.
    """
    help = "Seed customers, wallet funds, products, an order, decision records, and quality results"

    def handle(self, *args, **options):
        cust, _ = Customer.objects.get_or_create(name="Demo Customer", email="demo@example.com")
        wallet, _ = Wallet.objects.get_or_create(owner=cust)

        post_transaction(wallet=wallet, amount=Decimal("200.00"), reference="seed funds")

        notebook, _ = Product.objects.get_or_create(name="Notebook", category="Stationery", list_price=Decimal("30.00"))
        pen, _ = Product.objects.get_or_create(name="Pen Set", category="Stationery", list_price=Decimal("15.00"))

        order = Order.objects.create(customer=cust, wallet=wallet, discount=Decimal("10.00"))
        OrderItem.objects.create(order=order, product=notebook, quantity=2, unit_price=notebook.list_price)
        OrderItem.objects.create(order=order, product=pen, quantity=1, unit_price=pen.list_price)

        total = order.total()
        post_transaction(wallet=wallet, amount=-total, reference=f"order {order.id}")
        order.status = Order.PAID
        order.save(update_fields=["status"])

        DecisionRecord.objects.create(
            title="Chose service based transaction posting with DB trigger",
            context="SQLite demo without procedures. Need safety and clear outputs.",
            decision="Use Django service plus a non negative balance trigger. Mirror outputs in PaymentAttempt.",
            outcome="Atomic debits and credits with clear audit trail."
        )

        TestRun.objects.create(suite="unit", passed=15, failed=0, duration_ms=1200)
        LoadTestResult.objects.create(name="post_transaction ramp", rps_avg=120.0, p95_ms=45, errors=0, notes="Local run")

        self.stdout.write(self.style.SUCCESS(f"Seed complete. Customer {cust.name}. Wallet balance {wallet.balance}. Order {order.id} is {order.status}."))
