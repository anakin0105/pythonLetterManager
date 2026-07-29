from django.urls import path
from .views import AttemptListView

urlpatterns = [
    path('', AttemptListView.as_view(), name='attempt_list'),
]
