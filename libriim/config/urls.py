from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("", include("catalog.urls")),
    path("shporta/", include("cart.urls")),
    path("porosia/", include("orders.urls")),
    path("kontakt/", include("contact.urls")),
    path("llogaria/", include("accounts.urls")),
]

# Django serves uploaded images only while DEBUG=1. In production Nginx does it.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

admin.site.site_header = "LibriIm Admin"
admin.site.site_title = "LibriIm"
