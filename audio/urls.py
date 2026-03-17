from django.urls import path
from . import views

app_name = 'audio'

urlpatterns = [
    path('', views.browse, name='browse'),
    path('upload/', views.upload, name='upload'),
    path('my-tracks/', views.my_tracks, name='my_tracks'),
    path('track/<int:pk>/', views.track_detail, name='track_detail'),
    path('track/<int:pk>/delete/', views.delete_track, name='delete_track'),
    path('track/<int:pk>/stream/', views.stream_track, name='stream_track'),
    path('genre/<slug:slug>/', views.genre_detail, name='genre'),
    path('playlists/', views.playlist_list, name='playlist_list'),
    path('playlists/create/', views.playlist_create, name='playlist_create'),
    path('playlists/<int:pk>/', views.playlist_detail, name='playlist_detail'),
    path('playlists/<int:playlist_pk>/add/<int:track_pk>/', views.playlist_add_track, name='playlist_add_track'),
]
