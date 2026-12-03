from django import forms
from .models import MaterialPurchase


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = MaterialPurchase
        fields = ['supplier', 'item', 'quantity', 'unit', 'rate', 'amount_paid', 'date']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = 'form-select' if isinstance(field.widget, forms.Select) else 'form-control'
            field.widget.attrs['class'] = css