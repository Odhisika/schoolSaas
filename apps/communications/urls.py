from django.urls import path
from . import views

app_name = 'communications'

urlpatterns = [
    path('', views.communication_center, name='index'),
    path('<int:announcement_id>/delete/', views.announcement_delete, name='delete'),
]
