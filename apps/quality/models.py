from django.db import models

class TestRun(models.Model):
    """
    Records summary results from unit or integration test suites.
    Gives visible evidence of test discipline.
    """
    suite = models.CharField(max_length=120)
    passed = models.IntegerField(default=0)
    failed = models.IntegerField(default=0)
    duration_ms = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self) -> str:
        return f"{self.suite} run {self.id}"

class LoadTestResult(models.Model):
    """
    Stores metrics from a simple load exercise.
    Shows average throughput and ninety fifth percentile latency.
    """
    name = models.CharField(max_length=120)
    rps_avg = models.FloatField()
    p95_ms = models.IntegerField()
    errors = models.IntegerField(default=0)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self) -> str:
        return self.name
