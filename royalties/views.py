from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from .models import RoyaltyRecord


@login_required
def royalty_dashboard(request):
    records = RoyaltyRecord.objects.filter(artist=request.user).select_related('track')
    total_earned = records.aggregate(total=Sum('amount'))['total'] or 0
    total_paid = records.filter(is_paid=True).aggregate(total=Sum('amount'))['total'] or 0
    pending = total_earned - total_paid
    return render(request, 'royalties/dashboard.html', {
        'records': records[:100],
        'total_earned': total_earned,
        'total_paid': total_paid,
        'pending': pending,
    })
