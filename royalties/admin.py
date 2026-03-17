from django.contrib import admin
from .models import RoyaltyRecord, RoyaltyPayout


@admin.register(RoyaltyRecord)
class RoyaltyRecordAdmin(admin.ModelAdmin):
    list_display = ('artist', 'track', 'amount', 'is_paid', 'created_at')
    list_filter = ('is_paid', 'created_at')
    search_fields = ('artist__username', 'track__title')
    readonly_fields = ('created_at',)
    actions = ['mark_as_paid']

    def mark_as_paid(self, request, queryset):
        from django.utils import timezone
        queryset.update(is_paid=True, paid_at=timezone.now())
        self.message_user(request, f'{queryset.count()} records marked as paid.')
    mark_as_paid.short_description = 'Mark selected records as paid'


@admin.register(RoyaltyPayout)
class RoyaltyPayoutAdmin(admin.ModelAdmin):
    list_display = ('artist', 'amount', 'created_at')
    readonly_fields = ('created_at',)
