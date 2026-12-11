from django.urls import path

from web_tasks import views


app_name = "tasks"

urlpatterns = [
    path("", views.task_list, name="list"),
    path("tasks/<int:task_id>/toggle/", views.toggle_task, name="toggle"),
    path("tasks/<int:task_id>/delete/", views.delete_task, name="delete"),
    path("tasks/clear-completed/", views.clear_completed, name="clear_completed"),
]
