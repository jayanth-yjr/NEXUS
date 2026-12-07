import logging

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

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
        try:
            generate_roadmap_task.delay(run.pk)
        except Exception:
            logger.exception("Could not enqueue roadmap run %s", run.pk)
            run.status = RoadmapRun.Status.FAILED
            run.error_message = "The job queue is unavailable. Please try again later."
            run.save(update_fields=["status", "error_message", "updated_at"])
            messages.error(request, run.error_message)
        else:
            messages.success(request, "Roadmap request submitted.")
            return redirect("roadmap-detail", pk=run.pk)

    runs = RoadmapRun.objects.filter(user=request.user)[:20]
    return render(request, "roadmaps/dashboard.html", {"form": form, "runs": runs})


@login_required
def roadmap_detail(request, pk):
    run = get_object_or_404(RoadmapRun, pk=pk, user=request.user)
    return render(request, "roadmaps/detail.html", {"run": run})
