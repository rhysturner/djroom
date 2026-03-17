from django.urls import path
from . import views

app_name = 'royalties'

urlpatterns = [
    path('', views.royalty_dashboard, name='dashboard'),
]
