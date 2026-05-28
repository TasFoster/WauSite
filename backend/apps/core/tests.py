"""Integration tests for the core API flows. Run: python manage.py test"""
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APITestCase

from apps.forum.models import Section
from apps.library.models import Book

User = get_user_model()


class AuthFlowTests(APITestCase):
    def test_register_login_me(self):
        r = self.client.post("/api/v1/auth/register/", {
            "email": "a@x.com", "username": "alice", "password": "supersecret1",
        }, format="json")
        self.assertEqual(r.status_code, 201)

        r = self.client.post("/api/v1/auth/token/", {
            "email": "a@x.com", "password": "supersecret1",
        }, format="json")
        self.assertEqual(r.status_code, 200)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {r.data['access']}")

        r = self.client.get("/api/v1/auth/me/")
        self.assertEqual(r.data["username"], "alice")

    def test_follow_creates_notification(self):
        alice = User.objects.create_user("a@x.com", "alice", "supersecret1")
        User.objects.create_user("b@x.com", "bob", "supersecret1")
        self.client.force_authenticate(alice)
        r = self.client.post("/api/v1/auth/users/bob/follow/")
        self.assertTrue(r.data["following"])
        bob = User.objects.get(username="bob")
        self.assertEqual(bob.notifications.count(), 1)


class LibraryReaderTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("u@x.com", "reader", "supersecret1")
        self.client.force_authenticate(self.user)

    def test_upload_parse_and_read_txt(self):
        f = SimpleUploadedFile("b.txt", "Абзац один.\n\nАбзац два.".encode("utf-8"))
        r = self.client.post("/api/v1/library/books/", {
            "title": "Книга", "visibility": "public", "file": f,
        }, format="multipart")
        self.assertEqual(r.status_code, 201)
        self.assertEqual(r.data["status"], "ready")
        slug = r.data["slug"]

        r = self.client.get(f"/api/v1/reader/books/{slug}/content/")
        self.assertEqual(r.status_code, 200)
        self.assertIn("<p>", r.data["html"])

    def test_private_book_hidden_from_others(self):
        f = SimpleUploadedFile("p.txt", b"secret")
        r = self.client.post("/api/v1/library/books/", {
            "title": "Личное", "visibility": "private", "file": f,
        }, format="multipart")
        slug = r.data["slug"]

        other = User.objects.create_user("o@x.com", "other", "supersecret1")
        self.client.force_authenticate(other)
        r = self.client.get(f"/api/v1/reader/books/{slug}/content/")
        self.assertEqual(r.status_code, 403)

    def test_review_updates_rating(self):
        f = SimpleUploadedFile("r.txt", b"text")
        book_id = self.client.post("/api/v1/library/books/", {
            "title": "Рейтинг", "visibility": "public", "file": f,
        }, format="multipart").data["id"]
        self.client.post("/api/v1/social/reviews/", {
            "book": book_id, "rating": 4, "body_md": "Ок",
        }, format="json")
        book = Book.objects.get(id=book_id)
        self.assertEqual(book.avg_rating, 4.0)
        self.assertEqual(book.ratings_count, 1)


class ForumTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("f@x.com", "poster", "supersecret1")
        self.section = Section.objects.create(title="Общее")
        self.client.force_authenticate(self.user)

    def test_thread_and_markdown_post(self):
        tid = self.client.post("/api/v1/forum/threads/", {
            "section": self.section.id, "title": "Тема",
        }, format="json").data["id"]
        r = self.client.post("/api/v1/forum/posts/", {
            "thread": tid, "body_md": "**жирный**",
        }, format="json")
        self.assertEqual(r.status_code, 201)
        self.assertIn("<strong>", r.data["body_html"])

    def test_locked_thread_rejects_posts(self):
        from apps.forum.models import Thread
        thread = Thread.objects.create(
            section=self.section, author=self.user, title="Закрыто", is_locked=True,
        )
        r = self.client.post("/api/v1/forum/posts/", {
            "thread": thread.id, "body_md": "hi",
        }, format="json")
        self.assertEqual(r.status_code, 403)


class MessengerTests(APITestCase):
    def setUp(self):
        self.alice = User.objects.create_user("a@x.com", "alice", "supersecret1")
        self.bob = User.objects.create_user("b@x.com", "bob", "supersecret1")
        self.client.force_authenticate(self.alice)

    def test_direct_conversation_and_message(self):
        r = self.client.post("/api/v1/messenger/conversations/start_direct/",
                             {"user": self.bob.id}, format="json")
        self.assertEqual(r.status_code, 200)
        convo_id = r.data["id"]

        r = self.client.post("/api/v1/messenger/messages/",
                             {"conversation": convo_id, "body": "Привет"}, format="json")
        self.assertEqual(r.status_code, 201)

        # Same pair returns the same conversation (no duplicate).
        r2 = self.client.post("/api/v1/messenger/conversations/start_direct/",
                              {"user": self.bob.id}, format="json")
        self.assertEqual(r2.data["id"], convo_id)

    def test_non_member_cannot_post(self):
        convo_id = self.client.post("/api/v1/messenger/conversations/start_direct/",
                                    {"user": self.bob.id}, format="json").data["id"]
        intruder = User.objects.create_user("i@x.com", "intruder", "supersecret1")
        self.client.force_authenticate(intruder)
        r = self.client.post("/api/v1/messenger/messages/",
                             {"conversation": convo_id, "body": "spy"}, format="json")
        self.assertIn(r.status_code, (403, 400))
