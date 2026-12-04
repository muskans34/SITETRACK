from django import forms
from sites_app.forms import BootstrapFormMixin
from .models import MaterialPurchase


class PurchaseForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = MaterialPurchase
        fields = ['supplier', 'item', 'quantity', 'unit', 'rate', 'amount_paid', 'date']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}