from django.contrib import messages
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.models import User
from django.contrib.auth.views import redirect_to_login
from django.db import transaction
from django.http import Http404
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_POST

from .forms import ProfileUpdateForm, RegistrationForm
from .models import Profile


PUBLIC_PAGES = {
    'about',
    'contact',
    'index',
    'map',
    'source-details',
    'sources',
}
MEMBER_PAGES = {'billing', 'dashboard', 'my-reports', 'report'}
OFFICER_PAGES = {'manage-reports', 'manage-sources'}
ADMINISTRATOR_PAGES = {'admin', 'manage-locations'}
PAGE_NAMES = PUBLIC_PAGES | MEMBER_PAGES | OFFICER_PAGES | ADMINISTRATOR_PAGES


def _profile_for(user):
    defaults = {'role': 'administrator'} if user.is_superuser else {}
    profile, _ = Profile.objects.get_or_create(user=user, defaults=defaults)
    return profile


def _existing_profile(user):
    try:
        return user.profile
    except Profile.DoesNotExist:
        return None


def _user_role(user, profile=None):
    if user.is_superuser:
        return 'administrator'
    if profile is None:
        profile = _existing_profile(user)
    return profile.role if profile else 'community_member'


def _landing_page(user):
    role = _user_role(user)
    if role == 'administrator':
        return 'admin.html'
    if role == 'water_officer':
        return 'dashboard.html'
    return 'dashboard.html'


def _page_context(request):
    user = request.user
    profile = _existing_profile(user) if user.is_authenticated else None
    return {
        'user_role': _user_role(user, profile) if user.is_authenticated else '',
        'user_name': (
            (user.get_full_name() or user.username)
            if user.is_authenticated else ''
        ),
        'user_email': user.email if user.is_authenticated else '',
    }


def _show_form_errors(request, form):
    for errors in form.errors.values():
        for error in errors:
            messages.error(request, error)


@ensure_csrf_cookie
def frontend_home(request):
    return render(request, 'index.html', _page_context(request))


@ensure_csrf_cookie
def frontend_page(request, page_name):
    if page_name not in PAGE_NAMES:
        raise Http404

    if page_name in MEMBER_PAGES | OFFICER_PAGES | ADMINISTRATOR_PAGES:
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), reverse('login'))

        role = _user_role(request.user)
        if page_name in OFFICER_PAGES and role not in {
            'administrator',
            'water_officer',
        }:
            messages.error(request, 'You do not have permission to open that page.')
            return redirect('/dashboard.html')
        if page_name in ADMINISTRATOR_PAGES and role != 'administrator':
            messages.error(request, 'You do not have permission to open that page.')
            return redirect('/dashboard.html')

    context = _page_context(request)
    return render(request, f'{page_name}.html', context)


@ensure_csrf_cookie
def register_view(request):
    if request.user.is_authenticated:
        return redirect(_landing_page(request.user))

    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            user = form.save()
            Profile.objects.create(
                user=user,
                phone_number=form.cleaned_data['phone_number'],
                region=form.cleaned_data['region'],
            )
        messages.success(request, 'Your account was created. You can now log in.')
        return redirect('login')

    if request.method == 'POST':
        _show_form_errors(request, form)
    return render(request, 'register.html', {
        **_page_context(request),
        'form': form,
    })


@ensure_csrf_cookie
def login_view(request):
    if request.user.is_authenticated:
        return redirect(_landing_page(request.user))

    form = AuthenticationForm(request)
    if request.method == 'POST':
        post_data = request.POST.copy()
        email = post_data.get('username', '').strip().lower()
        matching_users = User.objects.filter(email__iexact=email)[:2]
        if matching_users.count() == 1:
            post_data['username'] = matching_users[0].get_username()
        else:
            post_data['username'] = email
        form = AuthenticationForm(request, data=post_data)
        next_url = request.POST.get('next', '')
        if form.is_valid():
            login(request, form.get_user())
            request.session.set_expiry(
                None if request.POST.get('remember_me') else 0
            )
            messages.success(request, 'You are now logged in.')
            if url_has_allowed_host_and_scheme(
                next_url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            ):
                return redirect(next_url)
            return redirect(_landing_page(request.user))

        messages.error(request, 'The email or password is incorrect.')

    return render(request, 'login.html', {
        **_page_context(request),
        'form': form,
        'next': request.GET.get('next', request.POST.get('next', '')),
    })


@require_POST
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')


@login_required(login_url='login')
@ensure_csrf_cookie
def profile_view(request):
    profile = _profile_for(request.user)
    form = ProfileUpdateForm(request.user, profile, request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Your profile has been updated.')
        return redirect('profile')

    if request.method == 'POST':
        _show_form_errors(request, form)

    context = _page_context(request)
    context.update({
        'form': form,
        'report_count': request.user.water_reports.count(),
    })
    return render(request, 'profile.html', context)


@login_required(login_url='login')
@ensure_csrf_cookie
def change_password_view(request):
    form = PasswordChangeForm(request.user, request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, 'Your password has been changed.')
        return redirect('profile')

    if request.method == 'POST':
        _show_form_errors(request, form)
    context = _page_context(request)
    context.update({
        'form': ProfileUpdateForm(request.user, _profile_for(request.user)),
        'password_form': form,
        'report_count': request.user.water_reports.count(),
    })
    return render(request, 'profile.html', context)
