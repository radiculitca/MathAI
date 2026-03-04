from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import Users


class UserLoginForm(AuthenticationForm):

    class Meta:
        model = Users


class UserRegistrationForm(UserCreationForm):
    first_name = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={"placeholder": "Твое имя"}),
    )
    username = forms.CharField(
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={"placeholder": "Твой логин"}),
    )
    email = forms.EmailField(
        required=True, widget=forms.EmailInput(attrs={"placeholder": "Твоя почта"})
    )

    class Meta:
        model = Users
        fields = ("first_name", "username", "email", "password1", "password2")

    def clean_username(self):
        username = self.cleaned_data.get("username")
        if Users.objects.filter(username=username).exists():
            raise forms.ValidationError("Этот логин уже занят")
        return username

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if Users.objects.filter(email=email).exists():
            raise forms.ValidationError("Эта почта уже зарегистрирована")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get("password1")
        password2 = cleaned_data.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Пароли не совпадают")
        return cleaned_data


class ProfileUpdateForm(forms.ModelForm):
    """Форма для обновления профиля пользователя"""

    class Meta:
        model = Users
        fields = (
            "first_name",
            "last_name",
            "middle_name",
            "email",
            "image",
            "status",
            "year",
        )
        widgets = {
            "first_name": forms.TextInput(
                attrs={"class": "input-box", "placeholder": "Имя"}
            ),
            "last_name": forms.TextInput(
                attrs={"class": "input-box", "placeholder": "Фамилия"}
            ),
            "middle_name": forms.TextInput(
                attrs={"class": "input-box", "placeholder": "Отчество"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "input-box", "placeholder": "email@example.com"}
            ),
            "status": forms.Select(attrs={"class": "input-box"}),
            "year": forms.Select(attrs={"class": "input-box"}),
            "image": forms.FileInput(attrs={"class": "input-box"}),
        }
