from django import forms
from .models import Expense, Payment, Invoice
from django.contrib.auth.forms import AuthenticationForm


class BootstrapFormMixin:
    """Adds Bootstrap classes and sensible money-input behaviour to a form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            widget.attrs['class'] = (
                'form-select' if isinstance(widget, forms.Select) else 'form-control'
            )
            if isinstance(field, forms.DecimalField):
                widget.attrs.update({
                    'min': '0',
                    'step': '0.01',
                    'placeholder': '0.00',
                    'onfocus': 'this.select()',
                })


class ExpenseForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['category', 'description', 'amount', 'date']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}


class PaymentForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Payment
        fields = ['amount', 'date', 'mode', 'note']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}


class InvoiceForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ['date', 'description', 'amount']
        widgets = {'date': forms.DateInput(attrs={'type': 'date'})}

class LoginForm(BootstrapFormMixin, AuthenticationForm):
    pass