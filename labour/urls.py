from django.urls import path
from . import views

urlpatterns = [
    path('sites/<int:site_pk>/attendance/', views.mark_attendance, name='mark_attendance'),
]