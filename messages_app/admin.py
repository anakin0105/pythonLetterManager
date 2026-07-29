from django.contrib import admin
from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('subject', 'created_at', 'updated_at')
    search_fields = ('subject', 'body')
    ordering = ('-created_at',)
    readonly_fields = ('created_at', 'updated_at')
