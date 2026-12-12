from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import User, normalize_email


class SignupForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "username")

    def clean_email(self):
        email = normalize_email(self.cleaned_data["email"])
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Bu e-posta zaten kullanılıyor.")
        return email

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username_key=username.casefold()).exists():
            raise forms.ValidationError("Bu kullanıcı adı zaten kullanılıyor.")
        return username


class LoginForm(AuthenticationForm):
    username = forms.EmailField(label="E-posta", max_length=254)
