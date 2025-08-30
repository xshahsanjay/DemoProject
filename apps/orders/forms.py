from django import forms
from .models import Order

class OrderForm(forms.ModelForm):

    """
    Keeps the wallet and customer consistent.
    Also attaches a small script that improves admin usability.
    """


    class Meta:
        model = Order
        fields = ["customer", "wallet", "discount", "notes"]

    class Media:
        js = ("orders/order_admin.js",)

    def clean(self):
        data = super().clean()
        wallet = data.get("wallet")
        customer = data.get("customer")
        if wallet and customer and wallet.owner_id != customer.id:
            self.add_error("wallet", "Selected wallet does not belong to this customer")
        return data
