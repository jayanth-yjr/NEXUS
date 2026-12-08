from django.conf import settings
from django.db import models
from django.db.models import Q


class RoadmapRun(models.Model):
    class Status(models.TextChoices):
        QUEUED = "queued", "Queued"
        RUNNING = "running", "Running"
        COMPLETED = "completed", "Completed"
        FAILED = "failed", "Failed"

    class ExperienceLevel(models.TextChoices):
        BEGINNER = "beginner", "Beginner"
        INTERMEDIATE = "intermediate", "Intermediate"
        ADVANCED = "advanced", "Advanced"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="roadmap_runs",
    )
    topic = models.CharField(max_length=200)
    duration_months = models.PositiveSmallIntegerField()
    experience_level = models.CharField(
        max_length=12,
        choices=ExperienceLevel.choices,
        default=ExperienceLevel.INTERMEDIATE,
    )
    hours_per_week = models.PositiveSmallIntegerField(default=5)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.QUEUED,
    )
    result = models.TextField(blank=True)
    error_message = models.CharField(max_length=255, blank=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(duration_months__gte=1) & Q(duration_months__lte=12),
                name="roadmap_duration_between_1_and_12",
            ),
            models.CheckConstraint(
                condition=Q(hours_per_week__gte=1) & Q(hours_per_week__lte=40),
                name="roadmap_hours_between_1_and_40",
            ),
        ]

    def __str__(self):
        return f"{self.topic} ({self.get_status_display()})"
