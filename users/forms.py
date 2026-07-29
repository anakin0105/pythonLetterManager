from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, UserChangeForm
from .models import User


class UserRegisterForm(UserCreationForm):
    class Meta:
        model = User
        fields = ("email", "phone", "password1", "password2")
        widgets = {
            "email": forms.EmailInput(attrs={
                "class": "form-control bg-dark text-white border-secondary",
                "placeholder": "email@example.com",
            }),
            "phone": forms.TextInput(attrs={
                "class": "form-control bg-dark text-white border-secondary",
                "placeholder": "+7...",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update({
            "class": "form-control bg-dark text-white border-secondary",
        })
        self.fields["password2"].widget.attrs.update({
            "class": "form-control bg-dark text-white border-secondary",
        })


class UserLoginForm(AuthenticationForm):
    username = forms.EmailField(
        label="Email",
        widget=forms.EmailInput(attrs={
            "class": "form-control bg-dark text-white border-secondary",
            "placeholder": "email@example.com",
        }),
    )
    password = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput(attrs={
            "class": "form-control bg-dark text-white border-secondary",
        }),
    )


class UserProfileForm(UserChangeForm):
    class Meta:
        model = User
        fields = ("email", "phone", "avatar")
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control bg-dark text-white border-secondary"}),
            "phone": forms.TextInput(attrs={"class": "form-control bg-dark text-white border-secondary"}),
            "avatar": forms.ClearableFileInput(attrs={"class": "form-control bg-dark text-white border-secondary"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields.pop("password", None)
