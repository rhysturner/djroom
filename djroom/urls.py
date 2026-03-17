from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('audio.urls', namespace='audio')),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('royalties/', include('royalties.urls', namespace='royalties')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

