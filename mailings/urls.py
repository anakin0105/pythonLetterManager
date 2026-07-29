from django.urls import path
from .views import (
    MailingListView,
    MailingCreateView,
    MailingUpdateView,
    MailingDeleteView,
    send_mailing,
    disable_mailing,
)

urlpatterns = [
    path("", MailingListView.as_view(), name="mailing_list"),
    path("create/", MailingCreateView.as_view(), name="mailing_create"),
    path("<int:pk>/edit/", MailingUpdateView.as_view(), name="mailing_edit"),
    path("<int:pk>/delete/", MailingDeleteView.as_view(), name="mailing_delete"),
    path("<int:pk>/send/", send_mailing, name="mailing_send"),
    path("<int:pk>/disable/", disable_mailing, name="mailing_disable"),
]