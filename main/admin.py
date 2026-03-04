from django.contrib import admin

# Register your models here.
from .models import Topics, Users, Chat, Message

admin.site.register(Users)


@admin.register(Topics)
class TopicsAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Chat)
class ChatAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "topic", "created_at")
    search_fields = ("user__username", "topic__name")
    readonly_fields = ("created_at",)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("id", "chat", "role", "timestamp")
    search_fields = ("chat__id", "content")
    readonly_fields = ("timestamp",)
    list_filter = ("role", "timestamp")
