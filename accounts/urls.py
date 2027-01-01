


#acounts/urls.py

from django.urls import path
from django.views.generic import RedirectView

app_name = "accounts"

urlpatterns = [
    # User and role administration is managed securely through Django Admin.
    path("", RedirectView.as_view(url="/admin/auth/user/", permanent=False), name="user_management"),
]
