"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', TemplateView.as_view(template_name='core/home.html'), name='home'),
    path('clients/', TemplateView.as_view(template_name='clients/client_list.html'), name='client_list'),
    path('messages/', TemplateView.as_view(template_name='messages_app/message_list.html'), name='message_list'),
    path('attempts/', TemplateView.as_view(template_name='attempts/attempt_list.html'), name='attempt_list'),
    path('statistics/', TemplateView.as_view(template_name='core/statistics.html'), name='statistics'),
    path('mailings/', TemplateView.as_view(template_name='mailings/mailing_list.html'), name='mailing_list'),
]