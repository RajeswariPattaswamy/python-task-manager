from urllib.parse import urlencode

from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from web_tasks.forms import TaskForm
from web_tasks.models import TaskItem


TASK_FILTERS = {"all", "active", "completed"}


def task_list(request):
    status = request.GET.get("status", "all")
    if status not in TASK_FILTERS:
        status = "all"
    query = request.GET.get("q", "").strip()

    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            TaskItem.objects.create(title=form.cleaned_data["title"])
            messages.success(request, "Task added.")
            return _list_redirect(status, query)
    else:
        form = TaskForm()

    active_tasks = TaskItem.objects.filter(completed=False)
    completed_tasks = TaskItem.objects.filter(completed=True)
    tasks = TaskItem.objects.all()
    if status == "active":
        tasks = tasks.filter(completed=False)
    elif status == "completed":
        tasks = tasks.filter(completed=True)
    if query:
        tasks = tasks.filter(title__icontains=query)

    return render(
        request,
        "web_tasks/task_list.html",
        {
            "form": form,
            "tasks": tasks,
            "status": status,
            "query": query,
            "total_count": TaskItem.objects.count(),
            "active_count": active_tasks.count(),
            "completed_count": completed_tasks.count(),
            "today": timezone.localdate(),
        },
    )


@require_POST
def toggle_task(request, task_id):
    task = get_object_or_404(TaskItem, pk=task_id)
    task.completed = not task.completed
    task.save(update_fields=["completed"])
    messages.success(
        request,
        "Task marked complete." if task.completed else "Task reopened.",
    )
    return _list_redirect(
        request.GET.get("status", "all"),
        request.GET.get("q", "").strip(),
    )


@require_POST
def delete_task(request, task_id):
    task = get_object_or_404(TaskItem, pk=task_id)
    task.delete()
    messages.success(request, "Task deleted.")
    return _list_redirect(
        request.GET.get("status", "all"),
        request.GET.get("q", "").strip(),
    )


@require_POST
def clear_completed(request):
    deleted_count, _ = TaskItem.objects.filter(completed=True).delete()
    messages.success(request, f"Cleared {deleted_count} completed task(s).")
    return _list_redirect(
        request.GET.get("status", "all"),
        request.GET.get("q", "").strip(),
    )


def _list_redirect(status, query):
    if status not in TASK_FILTERS:
        status = "all"
    return redirect(f"{reverse('tasks:list')}?{urlencode({'status': status, 'q': query})}")
