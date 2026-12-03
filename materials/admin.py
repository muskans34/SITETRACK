from django.contrib import admin
from .models import Supplier, MaterialPurchase

admin.site.register(Supplier)


@admin.register(MaterialPurchase)
class MaterialPurchaseAdmin(admin.ModelAdmin):
    list_display = ('date', 'site', 'supplier', 'item', 'quantity', 'unit', 'rate', 'amount_paid')
    list_filter = ('site', 'supplier')