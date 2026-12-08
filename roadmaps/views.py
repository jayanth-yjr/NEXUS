import logging

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_GET

from .forms import RoadmapRequestForm, SignUpForm
from .models import RoadmapRun
from .tasks import generate_roadmap_task

logger = logging.getLogger(__name__)


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("dashboard")
    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard(request):
    form = RoadmapRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        run = form.save(commit=False)
        run.user = request.user
        run.save()
        transaction.on_commit(lambda: _enqueue_roadmap(run.pk, request))
        return redirect("roadmap-detail", pk=run.pk)

    page = Paginator(RoadmapRun.objects.filter(user=request.user), 10).get_page(
        request.GET.get("page")
    )
    return render(request, "roadmaps/dashboard.html", {"form": form, "page": page})


def _enqueue_roadmap(run_id, request):
    try:
        generate_roadmap_task.delay(run_id)
    except Exception:
        logger.exception("Could not enqueue roadmap run %s", run_id)
        message = "The job queue is unavailable. Please submit your request again later."
        RoadmapRun.objects.filter(
            pk=run_id,
            user=request.user,
            status=RoadmapRun.Status.QUEUED,
        ).update(
            status=RoadmapRun.Status.FAILED,
            error_message=message,
            updated_at=timezone.now(),
        )
        messages.error(request, message)
    else:
        messages.success(request, "Roadmap request submitted.")


@login_required
def roadmap_detail(request, pk):
    run = get_object_or_404(RoadmapRun, pk=pk, user=request.user)
    return render(request, "roadmaps/detail.html", {"run": run})


@require_GET
def ready(request):
    from django.db import connection

    try:
        connection.ensure_connection()
    except Exception:
        logger.exception("Readiness check failed")
        return JsonResponse({"status": "unavailable"}, status=503)
    return JsonResponse({"status": "ok"})
