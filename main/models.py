from django.db import models
from django.contrib.auth.models import AbstractUser


# Create your models here.
class Topics(models.Model):
    name = models.CharField(max_length=255, unique=True, verbose_name="Название темы")
    slug = models.SlugField(max_length=255, unique=True, verbose_name="URL темы")

    def __str__(self):
        return self.name

    class Meta:
        db_table = "topics"
        verbose_name = "Тему"
        verbose_name_plural = "Темы"


class Users(AbstractUser):
    middle_name = models.CharField(
        max_length=150, null=True, blank=True, verbose_name="Отчество"
    )
    image = models.ImageField(
        upload_to="profile_images/", null=True, blank=True, verbose_name="Фото профиля"
    )
    status = models.CharField(
        max_length=255, null=True, blank=True, verbose_name="Статус пользователя"
    )
    year = models.CharField(
        max_length=20, null=True, blank=True, verbose_name="Год обучения"
    )

    def __str__(self):
        return self.username

    class Meta:
        db_table = "users"
        verbose_name = "Пользователя"
        verbose_name_plural = "Пользователи"


class Chat(models.Model):
    user = models.ForeignKey(Users, on_delete=models.CASCADE, related_name="chats")
    topic = models.ForeignKey(
        Topics, on_delete=models.SET_NULL, null=True, blank=True, related_name="chats"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Чат {self.id} - {self.user.username} - {self.topic.name}"

    class Meta:
        db_table = "chats"
        verbose_name = "Чат"
        verbose_name_plural = "Чаты"


class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=255, verbose_name="Отправитель")
    content = models.TextField(verbose_name="Содержание сообщения")
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Сообщение {self.id} от {self.role} в чате {self.chat.id}"

    class Meta:
        db_table = "messages"
        verbose_name = "Сообщение"
        verbose_name_plural = "Сообщения"
