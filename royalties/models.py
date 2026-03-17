from django.db import models
from django.conf import settings


class RoyaltyRecord(models.Model):
    """Tracks royalty payments owed to artists per stream event."""

    artist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='royalty_records',
    )
    track = models.ForeignKey(
        'audio.AudioTrack',
        on_delete=models.CASCADE,
        related_name='royalty_records',
    )
    stream_event = models.OneToOneField(
        'audio.StreamEvent',
        on_delete=models.CASCADE,
        related_name='royalty_record',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=6)
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Royalty ${self.amount} for {self.artist.username} – {self.track.title}'


class RoyaltyPayout(models.Model):
    """Aggregated payout record when royalties are paid out to an artist."""

    artist = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='royalty_payouts',
    )
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Payout ${self.amount} to {self.artist.username}'
