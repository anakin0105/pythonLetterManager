from django.contrib import admin
from django.urls import path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),

    # Главная страница через шаблон
    path('', TemplateView.as_view(template_name='core/home.html'), name='home'),
]