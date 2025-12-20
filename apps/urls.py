from django.urls import include, path

urlpatterns = [
    path("accounts/", include("apps.users.urls")),

]
