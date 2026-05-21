from django.urls import path
from .views import create_company_view, CompaniesView, CompanyUpdateView, CompanyDeleteView

app_name = 'companies'

urlpatterns = [
    path('', CompaniesView.as_view(), name='list'),
    path('create', create_company_view, name='create'),
    path('<uuid:pk>/edit', CompanyUpdateView.as_view(), name='edit'),
    path('<uuid:pk>/delete', CompanyDeleteView.as_view(), name='delete'),
]
