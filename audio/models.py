from django.db import models
from django.conf import settings
from django.urls import reverse


class Genre(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse('audio:genre', kwargs={'slug': self.slug})


class AudioTrack(models.Model):
    TRACK_TYPE_CHOICES = [
        ('mix', 'DJ Mix'),
        ('radio', 'Radio Show'),
        ('podcast', 'Podcast'),
    ]

    artist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tracks',
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    track_type = models.CharField(max_length=20, choices=TRACK_TYPE_CHOICES, default='mix')
    genre = models.ForeignKey(Genre, on_delete=models.SET_NULL, null=True, blank=True, related_name='tracks')
    audio_file = models.FileField(upload_to='audio/')
    cover_image = models.ImageField(upload_to='covers/', blank=True, null=True)
    duration_seconds = models.PositiveIntegerField(default=0)
    play_count = models.PositiveIntegerField(default=0)
    is_published = models.BooleanField(default=True)
    allow_downloads = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} by {self.artist.username}'

    def get_absolute_url(self):
        return reverse('audio:track_detail', kwargs={'pk': self.pk})

    @property
    def duration_display(self):
        if not self.duration_seconds:
            return 'Unknown'
        hours, remainder = divmod(self.duration_seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        if hours:
            return f'{hours}:{minutes:02d}:{seconds:02d}'
        return f'{minutes}:{seconds:02d}'


class Playlist(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='playlists',
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    tracks = models.ManyToManyField(AudioTrack, through='PlaylistTrack', related_name='playlists', blank=True)
    is_public = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('audio:playlist_detail', kwargs={'pk': self.pk})


class PlaylistTrack(models.Model):
    playlist = models.ForeignKey(Playlist, on_delete=models.CASCADE)
    track = models.ForeignKey(AudioTrack, on_delete=models.CASCADE)
    position = models.PositiveIntegerField(default=0)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['position', 'added_at']
        unique_together = ('playlist', 'track')

    def __str__(self):
        return f'{self.playlist.title} – {self.track.title}'


class StreamEvent(models.Model):
    track = models.ForeignKey(AudioTrack, on_delete=models.CASCADE, related_name='stream_events')
    listener = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='stream_events',
    )
    streamed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-streamed_at']

    def __str__(self):
        return f'Stream of {self.track.title} at {self.streamed_at}'
