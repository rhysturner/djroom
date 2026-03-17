import io
from django.test import TestCase, Client
from django.urls import reverse
from accounts.models import User
from audio.models import AudioTrack, Genre, Playlist, StreamEvent
from royalties.models import RoyaltyRecord
from royalties.utils import record_stream


def make_fake_audio(name='test.mp3', size=1024):
    """Return a simple in-memory file-like object that looks like an audio file."""
    content = b'\x00' * size
    f = io.BytesIO(content)
    f.name = name
    f.size = size
    return f


class UserModelTests(TestCase):
    def test_create_user(self):
        user = User.objects.create_user(username='listener', password='pass123')
        self.assertEqual(str(user), 'listener')
        self.assertFalse(user.is_artist)

    def test_create_artist(self):
        artist = User.objects.create_user(username='djtest', password='pass123', is_artist=True)
        self.assertTrue(artist.is_artist)

    def test_get_display_name_full_name(self):
        user = User.objects.create_user(username='djtest', password='x', first_name='DJ', last_name='Test')
        self.assertEqual(user.get_display_name(), 'DJ Test')

    def test_get_display_name_fallback_username(self):
        user = User.objects.create_user(username='djtest2', password='x')
        self.assertEqual(user.get_display_name(), 'djtest2')


class GenreModelTests(TestCase):
    def test_str(self):
        genre = Genre.objects.create(name='House', slug='house')
        self.assertEqual(str(genre), 'House')


class AudioTrackModelTests(TestCase):
    def setUp(self):
        self.artist = User.objects.create_user(username='djtrack', password='pass', is_artist=True)
        self.genre = Genre.objects.create(name='Techno', slug='techno')

    def test_str(self):
        track = AudioTrack.objects.create(
            artist=self.artist,
            title='Night Mix',
            audio_file='audio/test.mp3',
        )
        self.assertIn('Night Mix', str(track))
        self.assertIn('djtrack', str(track))

    def test_duration_display_minutes(self):
        track = AudioTrack(duration_seconds=185)
        self.assertEqual(track.duration_display, '3:05')

    def test_duration_display_hours(self):
        track = AudioTrack(duration_seconds=3723)
        self.assertEqual(track.duration_display, '1:02:03')

    def test_duration_display_unknown(self):
        track = AudioTrack(duration_seconds=0)
        self.assertEqual(track.duration_display, 'Unknown')


class RoyaltyUtilsTests(TestCase):
    def setUp(self):
        self.artist = User.objects.create_user(username='dj_royalty', password='pass', is_artist=True)
        self.track = AudioTrack.objects.create(
            artist=self.artist,
            title='Royalty Track',
            audio_file='audio/r.mp3',
        )

    def test_record_stream_creates_event_and_royalty(self):
        event = record_stream(self.track, listener=None)
        self.assertIsNotNone(event.pk)
        record = RoyaltyRecord.objects.get(stream_event=event)
        self.assertEqual(record.artist, self.artist)
        self.assertGreater(record.amount, 0)
        self.assertFalse(record.is_paid)

    def test_record_stream_with_listener(self):
        listener = User.objects.create_user(username='listener', password='pass')
        event = record_stream(self.track, listener=listener)
        self.assertEqual(event.listener, listener)


class BrowseViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.artist = User.objects.create_user(username='djbrowse', password='pass', is_artist=True)
        self.track = AudioTrack.objects.create(
            artist=self.artist,
            title='Browse Mix',
            audio_file='audio/b.mp3',
            is_published=True,
        )

    def test_browse_page_loads(self):
        resp = self.client.get(reverse('audio:browse'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Browse Mix')

    def test_browse_filter_by_type(self):
        resp = self.client.get(reverse('audio:browse') + '?type=mix')
        self.assertEqual(resp.status_code, 200)

    def test_browse_search(self):
        resp = self.client.get(reverse('audio:browse') + '?q=Browse')
        self.assertContains(resp, 'Browse Mix')

    def test_browse_search_no_results(self):
        resp = self.client.get(reverse('audio:browse') + '?q=nonexistent_track_xyz')
        self.assertNotContains(resp, 'Browse Mix')

    def test_unpublished_tracks_not_shown(self):
        AudioTrack.objects.create(
            artist=self.artist,
            title='Hidden Track',
            audio_file='audio/h.mp3',
            is_published=False,
        )
        resp = self.client.get(reverse('audio:browse'))
        self.assertNotContains(resp, 'Hidden Track')


class TrackDetailViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.artist = User.objects.create_user(username='djdetail', password='pass', is_artist=True)
        self.track = AudioTrack.objects.create(
            artist=self.artist,
            title='Detail Mix',
            audio_file='audio/d.mp3',
            is_published=True,
        )

    def test_track_detail_page(self):
        resp = self.client.get(reverse('audio:track_detail', kwargs={'pk': self.track.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Detail Mix')

    def test_unpublished_track_404(self):
        self.track.is_published = False
        self.track.save()
        resp = self.client.get(reverse('audio:track_detail', kwargs={'pk': self.track.pk}))
        self.assertEqual(resp.status_code, 404)


class StreamTrackViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.artist = User.objects.create_user(username='djstream', password='pass', is_artist=True)
        self.track = AudioTrack.objects.create(
            artist=self.artist,
            title='Stream Mix',
            audio_file='audio/s.mp3',
            is_published=True,
        )

    def test_stream_creates_royalty(self):
        resp = self.client.get(reverse('audio:stream_track', kwargs={'pk': self.track.pk}))
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(StreamEvent.objects.count(), 1)
        self.assertEqual(RoyaltyRecord.objects.count(), 1)

    def test_stream_increments_play_count(self):
        initial = self.track.play_count
        self.client.get(reverse('audio:stream_track', kwargs={'pk': self.track.pk}))
        resp = self.client.get(reverse('audio:stream_track', kwargs={'pk': self.track.pk}))
        data = resp.json()
        self.assertEqual(data['play_count'], initial + 2)


class UploadViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.artist = User.objects.create_user(username='djupload', password='pass', is_artist=True)
        self.listener = User.objects.create_user(username='listener', password='pass', is_artist=False)

    def test_upload_requires_login(self):
        resp = self.client.get(reverse('audio:upload'))
        self.assertRedirects(resp, '/accounts/login/?next=/upload/')

    def test_non_artist_redirected(self):
        self.client.login(username='listener', password='pass')
        resp = self.client.get(reverse('audio:upload'))
        self.assertRedirects(resp, reverse('accounts:profile'))


class RegistrationViewTests(TestCase):
    def setUp(self):
        self.client = Client()

    def test_registration_page_loads(self):
        resp = self.client.get(reverse('accounts:register'))
        self.assertEqual(resp.status_code, 200)

    def test_register_creates_user(self):
        resp = self.client.post(reverse('accounts:register'), {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
        })
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_register_as_artist(self):
        self.client.post(reverse('accounts:register'), {
            'username': 'newartist',
            'email': 'artist@example.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
            'is_artist': True,
        })
        user = User.objects.get(username='newartist')
        self.assertTrue(user.is_artist)


class PlaylistTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(username='playlist_user', password='pass')
        self.artist = User.objects.create_user(username='pl_artist', password='pass', is_artist=True)
        self.track = AudioTrack.objects.create(
            artist=self.artist, title='PL Track', audio_file='audio/p.mp3', is_published=True
        )

    def test_create_playlist(self):
        self.client.login(username='playlist_user', password='pass')
        resp = self.client.post(reverse('audio:playlist_create'), {
            'title': 'My Faves',
            'description': '',
            'is_public': True,
        })
        self.assertTrue(Playlist.objects.filter(title='My Faves', owner=self.user).exists())

    def test_playlist_detail_public(self):
        pl = Playlist.objects.create(owner=self.user, title='Public PL', is_public=True)
        resp = self.client.get(reverse('audio:playlist_detail', kwargs={'pk': pl.pk}))
        self.assertEqual(resp.status_code, 200)

    def test_playlist_detail_private_forbidden(self):
        other = User.objects.create_user(username='other', password='pass')
        pl = Playlist.objects.create(owner=other, title='Private PL', is_public=False)
        resp = self.client.get(reverse('audio:playlist_detail', kwargs={'pk': pl.pk}))
        self.assertEqual(resp.status_code, 404)


class ArtistDetailViewTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.artist = User.objects.create_user(username='djartist', password='pass', is_artist=True)

    def test_artist_page_loads(self):
        resp = self.client.get(reverse('accounts:artist_detail', kwargs={'username': 'djartist'}))
        self.assertEqual(resp.status_code, 200)

    def test_non_artist_404(self):
        User.objects.create_user(username='notanartist', password='pass', is_artist=False)
        resp = self.client.get(reverse('accounts:artist_detail', kwargs={'username': 'notanartist'}))
        self.assertEqual(resp.status_code, 404)


class RoyaltyDashboardTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.artist = User.objects.create_user(username='dj_dash', password='pass', is_artist=True)
        self.track = AudioTrack.objects.create(
            artist=self.artist, title='Dash Track', audio_file='audio/dash.mp3'
        )

    def test_royalty_dashboard_requires_login(self):
        resp = self.client.get(reverse('royalties:dashboard'))
        self.assertEqual(resp.status_code, 302)

    def test_royalty_dashboard_shows_records(self):
        record_stream(self.track, listener=None)
        self.client.login(username='dj_dash', password='pass')
        resp = self.client.get(reverse('royalties:dashboard'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Dash Track')
