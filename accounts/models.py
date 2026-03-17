from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Extended user model with artist/listener profile fields."""

    BIO_MAX_LENGTH = 1000

    is_artist = models.BooleanField(default=False)
    bio = models.TextField(max_length=BIO_MAX_LENGTH, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    website = models.URLField(blank=True)
    location = models.CharField(max_length=100, blank=True)
    royalty_balance = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00
    )

    class Meta:
        verbose_name = 'user'
        verbose_name_plural = 'users'

    def __str__(self):
        return self.username

    def get_display_name(self):
        return self.get_full_name() or self.username
