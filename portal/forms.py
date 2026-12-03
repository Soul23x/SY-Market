from django import forms
from store.models import Store
from .models import SubscriptionPayment


class StoreCreateForm(forms.ModelForm):
    class Meta:
        model = Store
        fields = ['name', 'subdomain', 'description', 'contact_phone', 'contact_email']


class SubscriptionPaymentForm(forms.ModelForm):
    class Meta:
        model = SubscriptionPayment
        fields = ['method', 'transaction_id', 'sender_phone', 'amount']