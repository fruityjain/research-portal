from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Category, Paper


class AccessAndCrudTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("boss", "b@x.com", "pass12345!")
        self.u1 = User.objects.create_user("u1", "u1@x.com", "pass12345!")
        self.u2 = User.objects.create_user("u2", "u2@x.com", "pass12345!")
        self.cat = Category.objects.create(name="AI")
        self.paper = Paper.objects.create(
            title="Paper One", abstract="x" * 60, authors="A", category=self.cat, submitted_by=self.u1
        )

    def test_anonymous_redirected_to_login(self):
        for name in ["home", "paper_list", "paper_create", "category_list"]:
            r = self.client.get(reverse(name))
            self.assertEqual(r.status_code, 302)
            self.assertIn("/accounts/login/", r.url)

    def test_roles_assigned(self):
        self.assertEqual(self.admin.profile.role, "ADMIN")
        self.assertEqual(self.u1.profile.role, "USER")

    def test_user_blocked_from_admin_pages(self):
        self.client.login(username="u1", password="pass12345!")
        self.assertEqual(self.client.get(reverse("category_list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("user_list")).status_code, 403)
        self.assertEqual(self.client.post(reverse("review_create", args=[self.paper.pk])).status_code, 403)

    def test_user_cannot_edit_or_delete_others_paper(self):
        self.client.login(username="u2", password="pass12345!")
        self.assertEqual(self.client.get(reverse("paper_update", args=[self.paper.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("paper_delete", args=[self.paper.pk])).status_code, 403)
        self.assertTrue(Paper.objects.filter(pk=self.paper.pk).exists())

    def test_owner_can_update_and_delete(self):
        self.client.login(username="u1", password="pass12345!")
        r = self.client.post(
            reverse("paper_update", args=[self.paper.pk]),
            {"title": "Renamed Paper", "authors": "A", "category": self.cat.pk, "keywords": "", "abstract": "y" * 60},
        )
        self.assertEqual(r.status_code, 302)
        self.paper.refresh_from_db()
        self.assertEqual(self.paper.title, "Renamed Paper")
        self.client.post(reverse("paper_delete", args=[self.paper.pk]))
        self.assertFalse(Paper.objects.filter(pk=self.paper.pk).exists())

    def test_admin_review_changes_status(self):
        self.client.login(username="boss", password="pass12345!")
        self.client.post(
            reverse("review_create", args=[self.paper.pk]),
            {"rating": 8, "decision": "ACCEPTED", "comments": "Good"},
        )
        self.paper.refresh_from_db()
        self.assertEqual(self.paper.status, "ACCEPTED")

    def test_search_and_filter(self):
        self.client.login(username="u1", password="pass12345!")
        r = self.client.get(reverse("paper_list"), {"q": "One", "category": self.cat.pk})
        self.assertContains(r, "Paper One")
        r = self.client.get(reverse("paper_list"), {"q": "zzzz"})
        self.assertNotContains(r, "Paper One")

    def test_validation_errors(self):
        self.client.login(username="u1", password="pass12345!")
        r = self.client.post(reverse("paper_create"), {"title": "abc", "abstract": "short"})
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, "at least 5 characters")
