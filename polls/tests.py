from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from .models import Poll, PollOption, Vote
from .views import COOKIE


class PollFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.author = get_user_model().objects.create_user(
            username="Anketçi", email="author@example.com", password="Test!1234"
        )
        cls.poll = Poll.objects.create(author=cls.author, question="Bu akşam ne yapsam?")
        cls.first = PollOption.objects.create(poll=cls.poll, position=1, text="Sinema")
        cls.second = PollOption.objects.create(poll=cls.poll, position=2, text="Restoran")
        cls.detail = reverse("poll_detail", args=[cls.poll.pk])
        cls.vote = reverse("poll_vote", args=[cls.poll.pk])

    def test_feed_and_pagination(self):
        for number in range(12):
            Poll.objects.create(author=self.author, question=f"Örnek soru {number}")
        first_page = self.client.get("/")
        self.assertNotContains(first_page, self.poll.question)
        self.assertEqual(len(first_page.context["page"]), 12)
        second_page = self.client.get("/", {"sayfa": 2})
        self.assertContains(second_page, self.poll.question)
        self.assertContains(second_page, "Anketçi")
        self.assertNotContains(second_page, self.author.email)

    def test_only_member_can_create_with_two_to_five_options(self):
        url = reverse("poll_create")
        data = {"question": "Yarın ne yapalım?", "option_1": " Park ", "option_2": "Sahil"}
        self.assertRedirects(self.client.post(url, data), f"/giris/?next={url}")
        self.client.force_login(self.author)
        self.assertContains(self.client.post(url, {**data, "option_2": " park "}), "Bu seçenek zaten var.")
        for invalid_data in (
            {**data, "option_2": " "},
            {**data, **{f"option_{index}": f"Seçenek {index}" for index in range(3, 7)}},
        ):
            self.assertContains(self.client.post(url, invalid_data), "2 ile 5 arasında seçenek ekle.")
        self.assertEqual(Poll.objects.count(), 1)
        for count in (2, 5):
            fields = {**data, **{f"option_{i}": f"Seçenek {i}" for i in range(3, count + 1)}}
            response = self.client.post(url, fields)
            created = Poll.objects.exclude(pk=self.poll.pk).first()
            self.assertRedirects(response, reverse("poll_detail", args=[created.pk]))
            self.assertEqual(created.options.count(), count)
            self.assertEqual(created.options.first().text, "Park")
            created.delete()

    def test_guest_vote_results_and_repeat_after_login(self):
        initial = self.client.get(self.detail)
        self.assertContains(initial, "Toplam 0 oy")
        self.assertTrue(initial.cookies[COOKIE]["httponly"])
        self.assertEqual(initial.cookies[COOKIE]["samesite"], "Lax")
        self.assertRedirects(self.client.post(self.vote, {"option": self.first.pk}), self.detail)
        result = self.client.get(self.detail)
        self.assertContains(result, "%100")
        self.assertContains(result, "Toplam 1 oy")
        self.client.force_login(self.author)
        duplicate = self.client.post(self.vote, {"option": self.second.pk}, follow=True)
        self.assertContains(duplicate, "Bu ankette zaten oy kullandın.")
        self.assertContains(duplicate, "Seçimin: Sinema")
        self.assertEqual(Vote.objects.count(), 1)
        self.assertIsNone(Vote.objects.get().voter)

    def test_member_vote_is_seen_in_another_browser(self):
        self.client.force_login(self.author)
        self.client.get(self.detail)
        self.client.post(self.vote, {"option": self.first.pk})
        other = Client()
        other.force_login(self.author)
        self.assertContains(other.get(self.detail), "Seçimin: Sinema")
        other.post(self.vote, {"option": self.second.pk})
        self.assertEqual(Vote.objects.count(), 1)

    def test_missing_cookie_and_foreign_option_do_not_create_votes(self):
        response = self.client.post(self.vote, {"option": self.first.pk}, follow=True)
        self.assertContains(response, "çerezlere izin ver")
        other_poll = Poll.objects.create(author=self.author, question="Başka bir soru")
        foreign = PollOption.objects.create(poll=other_poll, position=1, text="Başka")
        response = self.client.post(self.vote, {"option": foreign.pk}, follow=True)
        self.assertContains(response, "Geçerli bir seçenek işaretle.")
        self.assertFalse(Vote.objects.exists())
        self.assertEqual(self.client.get(self.vote).status_code, 405)

    @override_settings(DEBUG=False)
    def test_custom_404(self):
        response = self.client.get("/anket/hatali/")
        self.assertContains(response, "Sayfa bulunamadı", status_code=404)
