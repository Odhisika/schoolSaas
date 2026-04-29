from django.urls import path
from . import views

app_name = 'classes'

urlpatterns = [
    path('', views.class_list, name='list'),
    path('create/', views.class_create, name='create'),
    path('<int:class_id>/edit/', views.class_edit, name='edit'),
    path('<int:class_id>/delete/', views.class_delete, name='delete'),
]
