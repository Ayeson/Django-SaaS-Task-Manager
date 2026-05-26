from django.urls import path
from . import views
app_name = "tasks"
urlpatterns = [
    path("", views.kanban, name="kanban"),
    path("new/", views.task_create, name="create"),
    path("<int:pk>/move/", views.task_move, name="move"),
]
