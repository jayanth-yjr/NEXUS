import logging

from celery import shared_task

from nexus import generate_roadmap
from .models import RoadmapRun

logger = logging.getLogger(__name__)


@shared_task
def generate_roadmap_task(run_id):
    run = RoadmapRun.objects.get(pk=run_id)
    run.status = RoadmapRun.Status.RUNNING
    run.error_message = ""
    run.save(update_fields=["status", "error_message", "updated_at"])

    try:
        result = generate_roadmap(run.topic, run.duration_months)
    except Exception:
        logger.exception("Roadmap generation failed for run %s", run_id)
        run.status = RoadmapRun.Status.FAILED
        run.error_message = "Generation failed. Please try again later."
        run.save(update_fields=["status", "error_message", "updated_at"])
        raise

    run.result = result
    run.status = RoadmapRun.Status.COMPLETED
    run.save(update_fields=["result", "status", "updated_at"])
    return run.pk
