# apps/core/models.py
from django.db import models

class Customer(models.Model):

    """
    Business owner for wallets and orders.
    Kept separate from Django auth to keep the demo simple.
    This maps to real domain modeling and keeps admin forms fast.
    """



    name = models.CharField(max_length=120, unique=True)
    email = models.EmailField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.name

class DecisionRecord(models.Model):

    """
    Lightweight Architecture Decision Record.
    """

    title = models.CharField(max_length=200)
    context = models.TextField(help_text="Problem and options considered")
    decision = models.TextField(help_text="What was decided and why")
    outcome = models.TextField(blank=True, help_text="What happened after the decision")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title

class AuditLog(models.Model):
    """
    Simple audit trail.
    Shows that important actions are recorded with who did it and when.
    """
    actor = models.CharField(max_length=120, help_text="Who performed the action")
    action = models.CharField(max_length=120)
    target_model = models.CharField(max_length=120)
    target_id = models.CharField(max_length=120)
    message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self) -> str:
        return f"{self.action} on {self.target_model} {self.target_id}"
