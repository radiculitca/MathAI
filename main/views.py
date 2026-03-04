from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import redirect, render
from django.contrib import auth
from django.urls import reverse

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Topics, Chat, Message
from .services import get_math_chat_response

from .forms import UserLoginForm, UserRegistrationForm, ProfileUpdateForm


def welcome(request):
    return render(request, "main/welcome.html")


def registration(request):
    if request.method == "POST":
        form = UserRegistrationForm(data=request.POST)
        if form.is_valid():
            form.save()
            user = form.instance
            auth.login(
                request, user, backend="django.contrib.auth.backends.ModelBackend"
            )
            return HttpResponseRedirect(reverse("home"))
        else:
            # Форма содержит ошибки, передаём её в контекст
            context = {"form": form}
            return render(request, "main/registration.html", context)
    else:
        form = UserRegistrationForm()

    context = {"form": form}
    return render(request, "main/registration.html", context)


def login(request):
    if request.user.is_authenticated:
        return redirect(reverse("profile"))
    context = {}

    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")

        # Сохраняем username в контексте
        context["username"] = username

        user = auth.authenticate(username=username, password=password)
        if user:
            auth.login(request, user)
            return HttpResponseRedirect(reverse("profile"))
        else:
            context["error"] = "Неправильный логин или пароль"

    return render(request, "main/login.html", context)


@login_required
def home(request):
    topics = Topics.objects.all()
    # Получаем последние чаты пользователя, чтобы он мог к ним вернуться
    user_chats = Chat.objects.filter(user=request.user).order_by("-created_at")[:4]

    context = {
        "topics": topics,
        "user_chats": user_chats,
    }
    return render(request, "main/home.html", context)


@login_required
def start_topic_chat(request, topic_slug):
    # 1. Находим тему
    topic = get_object_or_404(Topics, slug=topic_slug)

    # 2. Создаем новый чат для текущего пользователя
    chat = Chat.objects.create(user=request.user, topic=topic)

    # 3. Генерируем приветствие ВРУЧНУЮ (без вызова ИИ)
    # Это экономит 1 запрос (RPM) и кучу токенов (TPM)
    welcome_text = (
        f"Привет! Я твой учитель по теме **{topic.name}**. "
        f"Я помогу тебе разобраться с теорией и решить задачи. "
        f"Что именно вызывает у тебя сложности?"
    )

    # 4. Сохраняем это приветствие в базу данных
    Message.objects.create(chat=chat, role="model", content=welcome_text)

    # 5. Перенаправляем на страницу чата, где пользователь увидит это сообщение
    return redirect("chat_detail", chat_id=chat.id)


@login_required
def chat_detail(request, chat_id):
    chat = get_object_or_404(Chat, id=chat_id, user=request.user)
    topics = Topics.objects.all()  # Для сайдбара

    if request.method == "POST":
        user_text = request.POST.get("text")
        if user_text:
            # 1. Сохраняем сообщение пользователя
            Message.objects.create(chat=chat, role="user", content=user_text)

            # 2. Собираем историю для ИИ из базы данных
            db_messages = list(chat.messages.all().order_by("timestamp"))
            history = []
            for msg in db_messages[:-1]:  # Все кроме последнего (оно пойдет как вопрос)
                history.append({"role": msg.role, "parts": [{"text": msg.content}]})

            # 3. Запрос к ИИ
            system_prompt = f"Ты учитель по теме {chat.topic.name}. Используй LaTeX."
            ai_response = get_math_chat_response(history, system_prompt, user_text)

            # 4. Сохраняем ответ ИИ
            Message.objects.create(chat=chat, role="model", content=ai_response)

            return redirect("chat_detail", chat_id=chat.id)

    context = {
        "chat": chat,
        "topics": topics,
        "messages": chat.messages.all().order_by("timestamp"),
    }
    return render(request, "main/chat.html", context)


def profile(request):
    if request.method == "POST":
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            return HttpResponseRedirect(reverse("profile"))
        else:
            context = {"form": form}
            return render(request, "main/profile.html", context)
    else:
        form = ProfileUpdateForm(instance=request.user)

    context = {"form": form}
    return render(request, "main/profile.html", context)


@login_required
def chat_history(request):
    user_chats = Chat.objects.filter(user=request.user).order_by("-created_at")
    context = {"user_chats": user_chats}
    return render(request, "main/chat-history.html", context)


def logout(request):
    auth.logout(request)
    return redirect(reverse("welcome"))
