from django.contrib import admin
from .models import AudioTrack, Genre, Playlist, PlaylistTrack, StreamEvent


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}
    list_display = ('name', 'slug')


@admin.register(AudioTrack)
class AudioTrackAdmin(admin.ModelAdmin):
    list_display = ('title', 'artist', 'track_type', 'genre', 'play_count', 'is_published', 'created_at')
    list_filter = ('track_type', 'genre', 'is_published')
    search_fields = ('title', 'artist__username', 'description')
    raw_id_fields = ('artist',)
    readonly_fields = ('play_count', 'created_at', 'updated_at')


@admin.register(Playlist)
class PlaylistAdmin(admin.ModelAdmin):
    list_display = ('title', 'owner', 'is_public', 'created_at')
    list_filter = ('is_public',)
    search_fields = ('title', 'owner__username')


@admin.register(StreamEvent)
class StreamEventAdmin(admin.ModelAdmin):
    list_display = ('track', 'listener', 'streamed_at')
    list_filter = ('streamed_at',)
    readonly_fields = ('streamed_at',)
