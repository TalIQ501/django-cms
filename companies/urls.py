from django.urls import path
from .views import create_company_view, CompaniesView, CompanyUpdateView, CompanyDeleteView

from .api_views import (
    CompanyList,
    CompanyCreate,
    CompanyUpdate,
    CompanyDelete
)

app_name = 'companies'

urlpatterns = [
    path('', CompaniesView.as_view(), name='list'),
    path('create', create_company_view, name='create'),
    path('<int:pk>/edit', CompanyUpdateView.as_view(), name='edit'),
    path('<int:pk>/delete', CompanyDeleteView.as_view(), name='delete'),

    path('api/', CompanyList.as_view()),
    path('api/create', CompanyCreate.as_view()),
    path('api/<int:pk>/update', CompanyUpdate.as_view()),
    path('api/<int:pk>/delete', CompanyDelete.as_view()),
]
