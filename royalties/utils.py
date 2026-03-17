from django.conf import settings
from decimal import Decimal


def record_stream(track, listener=None):
    """Record a stream event and create a royalty record for the artist."""
    from audio.models import StreamEvent
    from .models import RoyaltyRecord

    event = StreamEvent.objects.create(track=track, listener=listener)
    rate = Decimal(str(getattr(settings, 'ROYALTY_RATE_PER_STREAM', '0.004')))
    RoyaltyRecord.objects.create(
        artist=track.artist,
        track=track,
        stream_event=event,
        amount=rate,
    )
    return event
