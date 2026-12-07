from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .models import RoadmapRun
from .tasks import generate_roadmap_task


class RoadmapWebTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="alice", password="Strong-pass-123")
        self.client.force_login(self.user)

    def test_dashboard_requires_login(self):
        response = Client().get(reverse("dashboard"))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('dashboard')}",
        )

    def test_signup_creates_account_and_starts_session(self):
        client = Client()
        response = client.post(
            reverse("signup"),
            {
                "username": "charlie",
                "password1": "A-longer-password-123!",
                "password2": "A-longer-password-123!",
            },
        )

        user = User.objects.get(username="charlie")
        self.assertRedirects(response, reverse("dashboard"))
        self.assertEqual(int(client.session["_auth_user_id"]), user.pk)

    @patch("roadmaps.views.generate_roadmap_task.delay")
    def test_submitted_roadmap_is_owned_by_logged_in_user(self, enqueue):
        response = self.client.post(
            reverse("dashboard"),
            {"topic": "AI agents", "duration_months": 3},
        )

        run = RoadmapRun.objects.get()
        self.assertRedirects(response, reverse("roadmap-detail", args=[run.pk]))
        self.assertEqual(run.user, self.user)
        self.assertEqual(run.status, RoadmapRun.Status.QUEUED)
        enqueue.assert_called_once_with(run.pk)

    @patch("roadmaps.views.generate_roadmap_task.delay")
    def test_invalid_duration_does_not_enqueue_job(self, enqueue):
        response = self.client.post(
            reverse("dashboard"),
            {"topic": "AI agents", "duration_months": 13},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(RoadmapRun.objects.exists())
        enqueue.assert_not_called()

    @patch("roadmaps.views.generate_roadmap_task.delay", side_effect=ConnectionError)
    def test_unavailable_queue_is_reported_and_saved(self, enqueue):
        response = self.client.post(
            reverse("dashboard"),
            {"topic": "AI agents", "duration_months": 3},
        )

        run = RoadmapRun.objects.get()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(run.status, RoadmapRun.Status.FAILED)
        self.assertIn("queue is unavailable", run.error_message)

    def test_user_cannot_view_another_users_roadmap(self):
        other_user = User.objects.create_user(username="bob", password="Strong-pass-123")
        run = RoadmapRun.objects.create(
            user=other_user,
            topic="Private topic",
            duration_months=2,
        )

        response = self.client.get(reverse("roadmap-detail", args=[run.pk]))

        self.assertEqual(response.status_code, 404)

    @patch("roadmaps.tasks.generate_roadmap")
    def test_worker_stores_generated_result(self, generate):
        run = RoadmapRun.objects.create(
            user=self.user,
            topic="AI agents",
            duration_months=3,
        )
        generate.return_value = "A tested roadmap"

        generate_roadmap_task.run(run.pk)

        run.refresh_from_db()
        self.assertEqual(run.status, RoadmapRun.Status.COMPLETED)
        self.assertEqual(run.result, "A tested roadmap")

    @patch("roadmaps.tasks.generate_roadmap", side_effect=RuntimeError("provider details"))
    def test_worker_marks_failed_without_persisting_provider_error(self, generate):
        run = RoadmapRun.objects.create(
            user=self.user,
            topic="AI agents",
            duration_months=3,
        )

        with self.assertRaises(RuntimeError):
            generate_roadmap_task.run(run.pk)

        run.refresh_from_db()
        self.assertEqual(run.status, RoadmapRun.Status.FAILED)
        self.assertNotIn("provider details", run.error_message)
