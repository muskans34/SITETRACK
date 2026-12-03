from django.urls import path
from . import views

urlpatterns = [
    path('sites/<int:site_pk>/purchases/add/', views.add_purchase, name='add_purchase'),
    path('suppliers/dues/', views.supplier_dues, name='supplier_dues'),
]