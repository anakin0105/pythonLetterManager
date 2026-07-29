from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),

    # Главная и статистика
    path('', include('core.urls')),

    # Клиенты
    path('clients/', include('clients.urls')),

    # Сообщения
    path('messages/', include('messages_app.urls')),

    # Рассылки
    path('mailings/', include('mailings.urls')),

    # Попытки
    path('attempts/', include('attempts.urls')),

    #Пользователи
    path('users/', include('users.urls')),
]
