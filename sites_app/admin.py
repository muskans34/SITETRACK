from django.contrib import admin
from .models import Site,Expense,Payment

admin.site.register(Site)
admin.site.register(Expense)
admin.site.register(Payment)
