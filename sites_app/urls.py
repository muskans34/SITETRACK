from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('sites/',views.site_list,name='site_list'),
    path('sites/<int:pk>/',views.site_detail,name='site_detail'),
    path('sites/<int:pk>/expenses/add/', views.add_expense, name='add_expense'),
    path('sites/<int:pk>/payments/add/', views.add_payment, name='add_payment'),
    path('sites/<int:pk>/invoices/add/', views.add_invoice, name='add_invoice'),
    path('invoices/<int:pk>/pdf/', views.invoice_pdf, name='invoice_pdf'),
]
