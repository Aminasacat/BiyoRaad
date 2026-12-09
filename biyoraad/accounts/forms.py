from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.models import Q

from .models import Profile


class RegistrationForm(UserCreationForm):
    username = forms.EmailField(
        label='Email',
        max_length=150,
        widget=forms.EmailInput(attrs={'autocomplete': 'email'}),
    )
    full_name = forms.CharField(max_length=150)
    phone_number = forms.CharField(max_length=20)
    region = forms.ChoiceField(choices=Profile.REGION_CHOICES)
    terms_accepted = forms.BooleanField()

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ('username',)

    def clean_username(self):
        email = super().clean_username().strip().lower()
        existing_users = User.objects.filter(
            Q(username__iexact=email) | Q(email__iexact=email)
        )
        if existing_users.exists():
            raise ValidationError('An account with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['username']
        user.first_name = self.cleaned_data['full_name']
        if commit:
            user.save()
        return user


class ProfileUpdateForm(forms.Form):
    full_name = forms.CharField(max_length=150)
    email = forms.EmailField(max_length=150)
    phone_number = forms.CharField(max_length=20, required=False)
    region = forms.ChoiceField(choices=Profile.REGION_CHOICES)

    def __init__(self, user, profile, *args, **kwargs):
        self.user = user
        self.profile = profile
        initial = kwargs.get('initial', {})
        initial.update({
            'full_name': user.get_full_name() or user.username,
            'email': user.email,
            'phone_number': profile.phone_number,
            'region': profile.region,
        })
        kwargs['initial'] = initial
        super().__init__(*args, **kwargs)

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        other_users = User.objects.exclude(pk=self.user.pk).filter(
            Q(username__iexact=email) | Q(email__iexact=email)
        )
        if other_users.exists():
            raise ValidationError('An account with this email already exists.')
        return email

    def save(self):
        self.user.username = self.cleaned_data['email']
        self.user.email = self.cleaned_data['email']
        self.user.first_name = self.cleaned_data['full_name']
        self.user.last_name = ''
        self.user.save()

        self.profile.phone_number = self.cleaned_data['phone_number']
        self.profile.region = self.cleaned_data['region']
        self.profile.save()
        return self.profile
