from django.contrib.auth.models import AbstractUser, UserManager
from django.core.validators import MinLengthValidator, RegexValidator
from django.db import models


def normalize_email(value):
    return value.strip().casefold()


class AccountManager(UserManager):
    @classmethod
    def normalize_email(cls, email):
        return normalize_email(email or "")

    def get_by_natural_key(self, email):
        return self.get(email=normalize_email(email))


class User(AbstractUser):
    email = models.EmailField("e-posta", unique=True)
    username = models.CharField(
        "kullanıcı adı",
        max_length=24,
        unique=True,
        validators=[
            RegexValidator(
                r"^\w+$",
                "Yalnızca harf, rakam ve alt çizgi kullan.",
            ),
            MinLengthValidator(3),
        ],
    )
    username_key = models.CharField(max_length=72, unique=True, editable=False)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]
    objects = AccountManager()

    def save(self, *args, **kwargs):
        self.email = normalize_email(self.email)
        self.username = self.username.strip()
        self.username_key = self.username.casefold()
        if kwargs.get("update_fields") is not None and "username" in kwargs["update_fields"]:
            kwargs["update_fields"] = {*kwargs["update_fields"], "username_key"}
        return super().save(*args, **kwargs)
