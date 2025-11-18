from django.contrib import admin
from django.urls import path, include
from attendance.views import dashboard   # <-- add this

urlpatterns = [
    path('admin/', admin.site.urls),

    # Homepage = dashboard
    path('', dashboard, name='dashboard'),

    # Attendance app URLs
    path('attendance/', include('attendance.urls')),

    # Accounts (will work later when the file exists)
    path('accounts/', include('accounts.urls')),
]
