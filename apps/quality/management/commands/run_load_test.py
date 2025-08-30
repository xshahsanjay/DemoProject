# apps/quality/management/commands/run_load_test.py
import time
import statistics
import random
from decimal import Decimal
from django.core.management.base import BaseCommand
from apps.core.models import Customer
from apps.finance.models import Wallet
from apps.finance.services import post_transaction
from apps.quality.models import LoadTestResult

class Command(BaseCommand):
    """
    Exercises the posting path many times and stores summary metrics.
    This demonstrates complex testing scripts and performance awareness.
    """
    help = "Exercise post_transaction repeatedly and store summary metrics"

    def add_arguments(self, parser):
        parser.add_argument("--ops", type=int, default=200, help="Number of operations")
        parser.add_argument("--name", type=str, default="post_transaction load demo")

    def handle(self, *args, **opts):
        ops = opts["ops"]
        name = opts["name"]

        cust, _ = Customer.objects.get_or_create(name="Load Tester", email="load@test.local")
        wallet, _ = Wallet.objects.get_or_create(owner=cust)

        # fund the wallet
        post_transaction(wallet=wallet, amount=Decimal("10000.00"), reference="load seed")

        latencies = []
        errors = 0

        for i in range(ops):
            amt = Decimal(random.choice([5, 10, 20, -5, -10, -20]))
            t0 = time.perf_counter()
            res = post_transaction(wallet=wallet, amount=amt, reference=f"load {i}")
            t1 = time.perf_counter()
            latencies.append((t1 - t0) * 1000.0)
            if not res.get("ok"):
                errors += 1

        rps_avg = ops / (sum(latencies) / 1000.0)
        p95 = int(statistics.quantiles(latencies, n=20)[18]) if ops >= 20 else int(sorted(latencies)[-1])

        LoadTestResult.objects.create(name=name, rps_avg=rps_avg, p95_ms=p95, errors=errors, notes="Local SQLite run")
        self.stdout.write(self.style.SUCCESS(f"Load test complete. Avg RPS {rps_avg:.1f}  P95 {p95} ms  Errors {errors}"))
