from django.contrib.auth import login
from django.db import IntegrityError, transaction
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme

from .forms import SignupForm
from .models import User


def signup(request):
    target = request.POST.get("next", request.GET.get("next", ""))
    if not url_has_allowed_host_and_scheme(target, {request.get_host()}, require_https=request.is_secure()):
        target = ""
    form = SignupForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"]
        username_key = form.cleaned_data["username"].casefold()
        try:
            with transaction.atomic():
                user = form.save()
        except IntegrityError:
            if User.objects.filter(email=email).exists():
                form.add_error("email", "Bu e-posta zaten kullanılıyor.")
            if User.objects.filter(username_key=username_key).exists():
                form.add_error("username", "Bu kullanıcı adı zaten kullanılıyor.")
            if not form.errors:
                raise
        else:
            login(request, user)
            return redirect(target or "home")
    return render(request, "accounts/form.html", {"form": form, "next": target, "title": "Kayıt ol"})
