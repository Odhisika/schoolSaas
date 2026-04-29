from django.urls import path
from . import views

app_name = 'reportcards'

urlpatterns = [
    path('', views.report_card_list, name='list'),
    path('<int:student_id>/generate/', views.generate_report_card, name='generate'),
]
