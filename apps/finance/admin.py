from decimal import Decimal, InvalidOperation
from django.contrib import admin, messages
from django.shortcuts import render
from .models import Wallet, LedgerEntry, PaymentAttempt
from .services import post_transaction

@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):

    """
    Operator friendly wallet console.
    Read only balance prevents manual edits. Actions post through the service.
    """


    list_display = ("owner", "balance", "updated_at")
    search_fields = ("owner__name",)
    autocomplete_fields = ("owner",)
    readonly_fields = ("balance",)
    actions = ("credit_demo_amount", "adjust_balance")

    def credit_demo_amount(self, request, queryset):
        for wallet in queryset:
            post_transaction(wallet=wallet, amount=Decimal("50.00"), reference="admin demo credit")
        self.message_user(request, "Credited fifty to selected wallets")
    credit_demo_amount.short_description = "Credit fifty to selected wallets"

    def adjust_balance(self, request, queryset):
        """
        Action with an intermediate form.
        Accepts a number then posts a credit or debit for each selected wallet.
        """
        if "apply" in request.POST:
            raw_amount = request.POST.get("amount", "").strip()
            reference = request.POST.get("reference", "").strip() or "manual adjustment"
            try:
                amount = Decimal(raw_amount)
            except (InvalidOperation, TypeError):
                self.message_user(request, "Enter a valid number for amount", level=messages.ERROR)
                return None

            ok, fail = 0, 0
            for wallet in queryset:
                res = post_transaction(wallet=wallet, amount=amount, reference=reference)
                if res.get("ok"):
                    ok += 1
                else:
                    fail += 1
            self.message_user(request, f"Adjusted balances  success {ok}  failed {fail}")
            return None

        context = {
            "wallets": queryset,
            "action_checkbox_name": admin.helpers.ACTION_CHECKBOX_NAME,
        }
        return render(request, "admin/finance/wallet/adjust_balance.html", context)
    adjust_balance.short_description = "Adjust balance with amount and reference"

@admin.register(LedgerEntry)
class LedgerEntryAdmin(admin.ModelAdmin):

    """
    Read only ledger list that supports fast review and filtering.
    """

    list_display = ("id", "wallet", "entry_type", "amount", "balance_after", "reference", "created_at")
    list_filter = ("entry_type", "created_at")
    date_hierarchy = "created_at"
    search_fields = ("wallet__owner__name", "reference")
    list_select_related = ("wallet",)
    ordering = ("-id",)

@admin.register(PaymentAttempt)
class PaymentAttemptAdmin(admin.ModelAdmin):

    """
    Shows every call to the posting service and its outputs.
    This mirrors stored procedure outputs and helps debugging.
    """


    list_display = ("id", "wallet", "amount", "ok", "code", "balance_after", "created_at")
    list_filter = ("ok", "code", "created_at")
    date_hierarchy = "created_at"
    search_fields = ("wallet__owner__name", "code")
    list_select_related = ("wallet",)
