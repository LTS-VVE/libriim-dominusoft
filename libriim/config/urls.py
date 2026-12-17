from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from django.views.defaults import page_not_found, server_error

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("core.urls")),
    path("", include("catalog.urls")),
    path("shporta/", include("cart.urls")),
    path("porosia/", include("orders.urls")),
    path("kontakt/", include("contact.urls")),
    path("llogaria/", include("accounts.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += [
        path("404/", page_not_found, {"exception": Exception("preview")}),
        path("500/", server_error),
    ]

admin.site.site_header = "LibriIm Admin"
admin.site.site_title = "LibriIm"
