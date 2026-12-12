import hashlib
import secrets

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.core.signing import BadSignature
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST, require_safe

from .forms import PollForm, VoteForm
from .models import Poll, PollOption, Vote

COOKIE = "kararsizim_voter"
COOKIE_AGE = 180 * 24 * 60 * 60


def browser_hash(request):
    try:
        identity = request.get_signed_cookie(COOKIE, salt=COOKIE, max_age=COOKIE_AGE)
    except (KeyError, BadSignature):
        return None
    return hashlib.sha256(identity.encode()).hexdigest()


def existing_vote(poll, user, identity_hash):
    votes = poll.votes.select_related("option")
    if user.is_authenticated:
        account_vote = votes.filter(voter=user).first()
        if account_vote:
            return account_vote
    if identity_hash:
        return votes.filter(browser_hash=identity_hash).first()
    return None


@require_safe
def feed(request):
    polls = (
        Poll.objects.select_related("author")
        .annotate(total=Count("votes"))
        .prefetch_related("options")
        .order_by("-created_at", "-id")
    )
    page = Paginator(polls, 12).get_page(request.GET.get("sayfa"))
    return render(request, "home.html", {"page": page})


@login_required
@require_http_methods(["GET", "HEAD", "POST"])
def create(request):
    form = PollForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            poll = Poll.objects.create(author=request.user, question=form.cleaned_data["question"])
            PollOption.objects.bulk_create([
                PollOption(poll=poll, text=value, position=position)
                for position, value in enumerate(form.cleaned_data["options"], 1)
            ])
        return redirect("poll_detail", poll_id=poll.pk)
    return render(request, "polls/create.html", {"form": form})


@require_safe
def detail(request, poll_id):
    poll = get_object_or_404(Poll.objects.select_related("author"), pk=poll_id)
    options = list(poll.options.annotate(total=Count("votes")))
    total = sum(option.total for option in options)
    for option in options:
        option.percent = round(option.total * 100 / total) if total else 0
    identity_hash = browser_hash(request)
    current_vote = existing_vote(poll, request.user, identity_hash)
    response = render(request, "polls/detail.html", {
        "poll": poll,
        "options": options,
        "total": total,
        "current_vote": current_vote,
        "share_url": request.build_absolute_uri(reverse("poll_detail", args=[poll.pk])),
    })
    response["Cache-Control"] = "private, no-store"
    if not identity_hash and request.method == "GET":
        response.set_signed_cookie(
            COOKIE, secrets.token_urlsafe(32), salt=COOKIE, max_age=COOKIE_AGE,
            httponly=True, samesite="Lax", secure=request.is_secure() or not settings.DEBUG,
        )
    return response


@require_POST
def vote(request, poll_id):
    poll = get_object_or_404(Poll, pk=poll_id)
    destination = redirect("poll_detail", poll_id=poll.pk)
    identity_hash = browser_hash(request)
    if not identity_hash:
        messages.error(request, "Oy vermek için çerezlere izin ver ve tekrar dene.")
        return destination
    if existing_vote(poll, request.user, identity_hash):
        messages.info(request, "Bu ankette zaten oy kullandın.")
        return destination
    form = VoteForm(poll, request.POST)
    if not form.is_valid():
        messages.error(request, form.errors["option"][0])
        return destination
    try:
        with transaction.atomic():
            Vote.objects.create(
                poll=poll, option=form.cleaned_data["option"], browser_hash=identity_hash,
                voter=request.user if request.user.is_authenticated else None,
            )
    except IntegrityError:
        if not existing_vote(poll, request.user, identity_hash):
            raise
        messages.info(request, "Bu ankette zaten oy kullandın.")
    return destination
