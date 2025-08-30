from django.contrib import admin
from .models import TestRun, LoadTestResult

@admin.register(TestRun)
class TestRunAdmin(admin.ModelAdmin):
    """
    Shows test suite health at a glance.
    """
    list_display = ("suite", "passed", "failed", "duration_ms", "created_at")
    search_fields = ("suite",)

@admin.register(LoadTestResult)
class LoadTestResultAdmin(admin.ModelAdmin):
    """
    Presents basic performance signals for quick review.
    """
    list_display = ("name", "rps_avg", "p95_ms", "errors", "created_at")
    search_fields = ("name",)
