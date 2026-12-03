from django.urls import path

from . import views

urlpatterns = [
    path("requests/companies", views.CompaniesView.as_view()),
    path("requests/companies/<str:company_id>", views.QueueView.as_view()),
    path("requests/companies/<str:company_id>/form", views.FormView.as_view()),
    path("requests/companies/<str:company_id>/preview", views.PreviewView.as_view()),
    path("requests/companies/<str:company_id>/settings", views.SettingsView.as_view()),
    path("requests/kpis/<str:kpi_id>/list", views.KpiListView.as_view()),
    path("requests/<str:request_id>", views.RequestView.as_view()),
    path("requests/<str:request_id>/<str:action>", views.ActionView.as_view()),
]
