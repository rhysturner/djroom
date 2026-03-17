from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User


class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    is_artist = forms.BooleanField(required=False, label='Register as an artist')

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'is_artist', 'password1', 'password2')


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'bio', 'avatar', 'website', 'location')
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4}),
        }
