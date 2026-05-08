from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from .models import Job, Candidate, Application, Notification
from .forms import JobForm, CandidateApplyForm
from .utils import calculate_match_score


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect("job_list")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


@login_required
def job_list(request):
    jobs = Job.objects.all().order_by("-created_at")
    return render(request, "job_list.html", {"jobs": jobs})


@login_required
def job_create(request):
    form = JobForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("job_list")

    return render(request, "job_create.html", {"form": form})


@login_required
def apply_job(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    form = CandidateApplyForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        name = form.cleaned_data["name"]
        email = form.cleaned_data["email"]
        skills = form.cleaned_data["skills"]

        candidate, created = Candidate.objects.get_or_create(email=email, defaults={"name": name, "skills": skills})

        if not created:
            candidate.name = name
            candidate.skills = skills
            candidate.save()

        score = calculate_match_score(candidate.skills, job.required_skills)

        application, created = Application.objects.get_or_create(job=job, candidate=candidate, defaults={"score": score})

        if not created:
            application.score = score
            application.save()

        for user in User.objects.filter(is_staff=True):
            Notification.objects.create(user=user, application=application, message=f"New candidate {candidate.name} applied for {job.title}")

        return redirect("applications", job_id=job.id)

    return render(request, "apply_job.html", {"job": job, "form": form})


@login_required
def applications(request, job_id):
    job = get_object_or_404(Job, id=job_id)
    applications = Application.objects.filter(job=job).order_by("-score", "-applied_at")
    return render(request, "applications.html", {"job": job, "applications": applications})


@login_required
def notifications_view(request):
    notifications = Notification.objects.filter(user=request.user).order_by("-timestamp")
    return render(request, "notifications.html", {"notifications": notifications})


@login_required
def mark_notification(request, pk):
    notification = get_object_or_404(Notification, id=pk, user=request.user)
    notification.is_read = not notification.is_read
    notification.save()
    return redirect("notifications")