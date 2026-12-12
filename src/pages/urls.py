from django.urls import path

from . import views

urlpatterns = [
    path("", views.homePageView, name="home"),
    path("register/", views.register, name="register"),
    path("login/", views.loginView, name="login"),
    path("logout/", views.logoutView, name="logout"),
    path("notes/", views.notesView, name="notes"),
    path("note/<int:note_id>/", views.noteDetailView, name="note_detail"),
]
