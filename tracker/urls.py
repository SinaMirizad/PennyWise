from django.urls import path
from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("register/", views.register_view, name="register"),

    # REST APIs
    path("api/summary/", views.api_summary, name="api_summary"),
    path("api/transactions/", views.api_transactions, name="api_transactions"),
    path("api/transactions/<int:transaction_id>/", views.api_transaction_detail, name="api_transaction_detail"),
    path("api/categories/", views.api_categories, name="api_categories"),
]
