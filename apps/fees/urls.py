from django.urls import path
from . import views

app_name = 'fees'

urlpatterns = [
    path('', views.fee_dashboard, name='index'),
    path('structures/', views.fee_structure_list, name='structure_list'),
    path('structures/create/', views.fee_structure_create, name='structure_create'),
    path('structures/<int:structure_id>/delete/', views.fee_structure_delete, name='structure_delete'),
    path('payments/', views.payment_list, name='payment_list'),
    path('payments/create/', views.payment_create, name='payment_create'),
    path('payments/<int:payment_id>/delete/', views.payment_delete, name='payment_delete'),
    path('reports/', views.fee_reports, name='reports'),
]
