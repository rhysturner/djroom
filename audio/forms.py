import os
from django import forms
from django.conf import settings
from .models import AudioTrack, Playlist, Genre


class AudioUploadForm(forms.ModelForm):
    class Meta:
        model = AudioTrack
        fields = ('title', 'description', 'track_type', 'genre', 'audio_file', 'cover_image', 'allow_downloads')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }

    def clean_audio_file(self):
        audio_file = self.cleaned_data.get('audio_file')
        if audio_file:
            ext = os.path.splitext(audio_file.name)[1].lower()
            if ext not in settings.ALLOWED_AUDIO_EXTENSIONS:
                raise forms.ValidationError(
                    f'Unsupported file type. Allowed types: {", ".join(settings.ALLOWED_AUDIO_EXTENSIONS)}'
                )
            if audio_file.size > settings.MAX_AUDIO_UPLOAD_SIZE:
                max_mb = settings.MAX_AUDIO_UPLOAD_SIZE // (1024 * 1024)
                raise forms.ValidationError(f'File size must not exceed {max_mb} MB.')
        return audio_file


class PlaylistForm(forms.ModelForm):
    class Meta:
        model = Playlist
        fields = ('title', 'description', 'is_public')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }
