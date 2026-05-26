from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView, PasswordResetView, PasswordResetConfirmView
from django.contrib import messages
from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse_lazy
from django.views.generic import CreateView, DetailView, UpdateView
from .forms import RegisterForm, ProfileForm
from .models import User, Profile

class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("organizations:onboard")
    def form_valid(self, form):
        resp = super().form_valid(form)
        login(self.request, self.object)
        messages.success(self.request, "Account created successfully! Welcome aboard.")
        return resp

class AppLoginView(LoginView):
    template_name = "accounts/login.html"
    def get_success_url(self):
        self.request.user.get_profile()
        messages.success(self.request, f"Welcome back, {self.request.user.get_full_name() or self.request.user.username}!")
        return reverse_lazy("accounts:profile")

class AppLogoutView(LogoutView):
    template_name = "accounts/logout.html"
    http_method_names = ["get", "post"]
    next_page = reverse_lazy("landing")
    
    def dispatch(self, request, *args, **kwargs):
        messages.success(request, "You have been logged out successfully!")
        return super().dispatch(request, *args, **kwargs)

@login_required
def profile_view(request):
    profile = request.user.get_profile()
    return render(request, "accounts/profile.html", {"profile": profile, "user": request.user})

@login_required
def profile_edit(request):
    profile = request.user.get_profile()
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("accounts:profile")
    else:
        form = ProfileForm(instance=profile)
    return render(request, "accounts/profile_edit.html", {"form": form, "profile": profile})
