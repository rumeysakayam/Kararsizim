from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from accounts.forms import LoginForm
from accounts.views import signup
from polls import views as polls

urlpatterns = [
    path("", polls.feed, name="home"),
    path("anket/yeni/", polls.create, name="poll_create"),
    path("anket/<uuid:poll_id>/", polls.detail, name="poll_detail"),
    path("anket/<uuid:poll_id>/oy/", polls.vote, name="poll_vote"),
    path("kayit/", signup, name="signup"),
    path(
        "giris/",
        LoginView.as_view(
            authentication_form=LoginForm,
            template_name="accounts/form.html",
            extra_context={"title": "Giriş yap"},
        ),
        name="login",
    ),
    path("cikis/", LogoutView.as_view(), name="logout"),
    path("admin/", admin.site.urls),
]
