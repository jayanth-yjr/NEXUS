import logging

from celery import shared_task
from django.db import transaction
from django.utils import timezone

from .agent import generate_roadmap
from .models import RoadmapRun

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=60,
    retry_jitter=True,
    max_retries=2,
    acks_late=True,
    reject_on_worker_lost=True,
)
def generate_roadmap_task(self, run_id):
    with transaction.atomic():
        run = RoadmapRun.objects.select_for_update().get(pk=run_id)
        if run.status in (RoadmapRun.Status.COMPLETED, RoadmapRun.Status.FAILED):
            return run.pk
        run.status = RoadmapRun.Status.RUNNING
        run.error_message = ""
        run.attempts = self.request.retries + 1
        run.save(
            update_fields=["status", "error_message", "attempts", "updated_at"]
        )

    try:
        result = generate_roadmap(
            run.topic,
            run.duration_months,
            run.experience_level,
            run.hours_per_week,
        )
    except Exception:
        logger.exception("Roadmap generation failed for run %s", run_id)
        if self.request.retries >= self.max_retries:
            RoadmapRun.objects.filter(pk=run_id).update(
                status=RoadmapRun.Status.FAILED,
                error_message="Generation failed after several attempts. Please submit a new request.",
                updated_at=timezone.now(),
            )
        raise

    RoadmapRun.objects.filter(pk=run_id).update(
        result=result,
        status=RoadmapRun.Status.COMPLETED,
        error_message="",
        updated_at=timezone.now(),
    )
    return run.pk
