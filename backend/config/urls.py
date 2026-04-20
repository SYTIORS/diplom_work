from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from apps.common.views import HomePageView

urlpatterns = [
    path("", HomePageView.as_view(), name="home"),
    path("admin/", admin.site.urls),

   # path("accounts/", include("apps.accounts.urls")),
    path('contractors/', include(('apps.contractors.urls', 'contractors'), namespace='contractors')),
    path('requests/', include(('apps.requests_app.urls', 'requests_app'), namespace='requests_app')),
    path("references/", include("apps.references.urls")),
    path('dashboard/', include(('apps.dashboard.urls', 'dashboard'), namespace='dashboard')),
    path('reports/', include(('apps.reports.urls', 'reports'), namespace='reports')),
    path("common/", include("apps.common.urls")),
    path("accounts/", include(("apps.accounts.urls", "accounts"), namespace="accounts")),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)