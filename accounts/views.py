from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.models import User
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import RegisterForm
from .models import Profile
from .utils import admin_required


def register(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Welcome! Your account has been created.")
        return redirect("home")
    return render(request, "registration/register.html", {"form": form})


@admin_required
def user_list(request):
    users = User.objects.select_related("profile").order_by("username")
    return render(request, "accounts/user_list.html", {"users": users})


@admin_required
@require_POST
def toggle_role(request, pk):
    target = get_object_or_404(User, pk=pk)
    if target == request.user:
        messages.error(request, "You cannot change your own role.")
        return redirect("user_list")
    profile = target.profile
    profile.role = Profile.USER if profile.role == Profile.ADMIN else Profile.ADMIN
    profile.save()
    messages.success(request, f"{target.username} is now {profile.get_role_display()}.")
    return redirect("user_list")
