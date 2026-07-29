from django.urls import path
from .views import HomeView, StatisticsView

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('statistics/', StatisticsView.as_view(), name='statistics'),
]
