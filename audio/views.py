import os
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse, Http404
from django.views.decorators.http import require_POST
from django.conf import settings

try:
    from mutagen import File as MutagenFile
except ImportError:
    MutagenFile = None

from .models import AudioTrack, Playlist, PlaylistTrack, Genre, StreamEvent
from .forms import AudioUploadForm, PlaylistForm
from royalties.utils import record_stream


def browse(request):
    track_type = request.GET.get('type', '')
    genre_slug = request.GET.get('genre', '')
    query = request.GET.get('q', '').strip()

    tracks = AudioTrack.objects.filter(is_published=True).select_related('artist', 'genre')

    if track_type in ('mix', 'radio', 'podcast'):
        tracks = tracks.filter(track_type=track_type)

    if genre_slug:
        tracks = tracks.filter(genre__slug=genre_slug)

    if query:
        tracks = tracks.filter(
            Q(title__icontains=query) |
            Q(artist__username__icontains=query) |
            Q(description__icontains=query)
        )

    genres = Genre.objects.all()
    return render(request, 'audio/browse.html', {
        'tracks': tracks[:50],
        'genres': genres,
        'track_type': track_type,
        'genre_slug': genre_slug,
        'query': query,
    })


def track_detail(request, pk):
    track = get_object_or_404(AudioTrack, pk=pk, is_published=True)
    return render(request, 'audio/track_detail.html', {'track': track})


@login_required
def upload(request):
    if not request.user.is_artist:
        messages.error(request, 'Only artists can upload tracks. Update your profile to register as an artist.')
        return redirect('accounts:profile')

    if request.method == 'POST':
        form = AudioUploadForm(request.POST, request.FILES)
        if form.is_valid():
            track = form.save(commit=False)
            track.artist = request.user
            track.save()
            # Extract duration using mutagen if available
            if MutagenFile is not None:
                try:
                    audio = MutagenFile(track.audio_file.path)
                    if audio is not None and hasattr(audio, 'info') and hasattr(audio.info, 'length'):
                        track.duration_seconds = int(audio.info.length)
                        track.save(update_fields=['duration_seconds'])
                except Exception:
                    pass
            messages.success(request, f'"{track.title}" uploaded successfully!')
            return redirect('audio:track_detail', pk=track.pk)
    else:
        form = AudioUploadForm()
    return render(request, 'audio/upload.html', {'form': form})


@login_required
def my_tracks(request):
    tracks = request.user.tracks.all()
    return render(request, 'audio/my_tracks.html', {'tracks': tracks})


@login_required
def delete_track(request, pk):
    track = get_object_or_404(AudioTrack, pk=pk, artist=request.user)
    if request.method == 'POST':
        title = track.title
        # Remove the files from disk
        if track.audio_file:
            try:
                os.remove(track.audio_file.path)
            except OSError:
                pass
        if track.cover_image:
            try:
                os.remove(track.cover_image.path)
            except OSError:
                pass
        track.delete()
        messages.success(request, f'"{title}" deleted.')
        return redirect('audio:my_tracks')
    return render(request, 'audio/delete_track.html', {'track': track})


def stream_track(request, pk):
    track = get_object_or_404(AudioTrack, pk=pk, is_published=True)
    # Record the stream event
    listener = request.user if request.user.is_authenticated else None
    record_stream(track, listener)
    # Increment play count
    AudioTrack.objects.filter(pk=pk).update(play_count=track.play_count + 1)
    return JsonResponse({'status': 'ok', 'play_count': track.play_count + 1})


def genre_detail(request, slug):
    genre = get_object_or_404(Genre, slug=slug)
    tracks = AudioTrack.objects.filter(genre=genre, is_published=True).select_related('artist')
    return render(request, 'audio/genre.html', {'genre': genre, 'tracks': tracks})


@login_required
def playlist_list(request):
    playlists = request.user.playlists.prefetch_related('tracks')
    return render(request, 'audio/playlist_list.html', {'playlists': playlists})


@login_required
def playlist_create(request):
    if request.method == 'POST':
        form = PlaylistForm(request.POST)
        if form.is_valid():
            playlist = form.save(commit=False)
            playlist.owner = request.user
            playlist.save()
            messages.success(request, f'Playlist "{playlist.title}" created.')
            return redirect('audio:playlist_detail', pk=playlist.pk)
    else:
        form = PlaylistForm()
    return render(request, 'audio/playlist_form.html', {'form': form, 'action': 'Create'})


def playlist_detail(request, pk):
    playlist = get_object_or_404(Playlist, pk=pk)
    if not playlist.is_public and (not request.user.is_authenticated or playlist.owner != request.user):
        raise Http404
    tracks = playlist.tracks.filter(is_published=True).select_related('artist')
    return render(request, 'audio/playlist_detail.html', {'playlist': playlist, 'tracks': tracks})


@login_required
@require_POST
def playlist_add_track(request, playlist_pk, track_pk):
    playlist = get_object_or_404(Playlist, pk=playlist_pk, owner=request.user)
    track = get_object_or_404(AudioTrack, pk=track_pk, is_published=True)
    position = PlaylistTrack.objects.filter(playlist=playlist).count()
    PlaylistTrack.objects.get_or_create(playlist=playlist, track=track, defaults={'position': position})
    messages.success(request, f'Added "{track.title}" to "{playlist.title}".')
    return redirect('audio:track_detail', pk=track.pk)
