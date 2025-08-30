# apps/core/admin.py
from django.contrib import admin
from .models import Customer, DecisionRecord, AuditLog

@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """
    Fast search and clean list view for operators.
    """
    list_display = ("name", "email", "created_at")
    search_fields = ("name", "email")

@admin.register(DecisionRecord)
class DecisionRecordAdmin(admin.ModelAdmin):
    """
    Makes decision notes easy to find during reviews.
    """
    list_display = ("title", "created_at")
    search_fields = ("title", "context", "decision")

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """
    Simple audit list with broad search.
    """
    list_display = ("actor", "action", "target_model", "target_id", "created_at")
    search_fields = ("actor", "action", "target_model", "target_id", "message")
