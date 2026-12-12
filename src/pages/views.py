import logging

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db import connection
from django.shortcuts import get_object_or_404, redirect, render

from .models import Note

logger = logging.getLogger(__name__)


def homePageView(request):
    return render(request, "pages/home.html")


def register(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        if username and password:
            if not User.objects.filter(username=username).exists():
                user = User.objects.create_user(username=username, password=password)
                login(request, user)
                return redirect("notes")
            return render(request, "pages/register.html", {"error": "Username is already taken"})
    return render(request, "pages/register.html")


def loginView(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")

        # FLAW 4: hardcoded administrator backdoor
        if username == "admin" and password == "admin":
            user, _ = User.objects.get_or_create(username="admin")
            user.set_password("admin")
            user.save()
        else:
            user = authenticate(
                username=username,
                password=password
            )

        # FIX 4:
        #user = authenticate(
        #    username=username,
        #    password=password
        #)

        if user is not None:
            login(request, user)
            return redirect("notes")

        # FLAW 5: failed login attempts are not logged.
        # FIX 5: uncomment this line to log the failed attempt.
        #logger.warning("Failed login attempt for user %s", username)
        return render(
            request,
            "pages/login.html",
            {"error": "Login failed"}
        )

    return render(request, "pages/login.html")

def logoutView(request):
    logout(request)
    return redirect("home")


@login_required
def notesView(request):
    search = request.POST.get("search", "")
    found = Note.objects.filter(owner=request.user)

    if request.method == "POST" and "title" in request.POST:
        title = request.POST.get("title", "")
        content = request.POST.get("content", "")
        secret = request.POST.get("secret", "")

        # FLAW 2: secret is stored in plaintext.
        Note.objects.create(owner=request.user, title=title, content=content, secret=secret)
        # FIX 2: replace the plaintext save above with:
        #from cryptography.fernet import Fernet
        #from django.conf import settings
        #secret = Fernet(settings.NOTE_ENCRYPTION_KEY).encrypt(secret.encode()).decode()
        #Note.objects.create(owner=request.user, title=title, content=content, secret=secret)

    if request.method == "POST" and "search" in request.POST:

        # FLAW 3: SQL injection through string formatting.
        query = f"SELECT * FROM notes_note WHERE title = '{search}'"

        with connection.cursor() as cursor:
            cursor.execute(query)
            rows = cursor.fetchall()

        ids = [row[0] for row in rows]
        found = Note.objects.filter(id__in=ids)

        # FIX 3:
        # found = Note.objects.filter(owner=request.user, title=search)

    return render(request, "pages/notes.html", {"notes": found, "search": search})


@login_required
def noteDetailView(request, note_id):
    # FLAW 1
    note = get_object_or_404(Note, id=note_id)

    # FIX 1
    # note = get_object_or_404(
    #     Note,
    #     id=note_id,
    #     owner=request.user
    # )

    secret = note.secret
    # FIX 2: use this when secrets are encrypted before storage.
    #from cryptography.fernet import Fernet
    #from django.conf import settings
    #secret = Fernet(settings.NOTE_ENCRYPTION_KEY).decrypt(secret.encode()).decode()

    return render(request, "pages/detail.html", {"note": note, "secret": secret})
