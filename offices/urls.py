from django.urls import path
from .views import create_office_type_view, create_office_view, create_buildings_view, offices_view

urlpatterns = [
    path('offices', offices_view, name='offices'),
    path('office-types/create', create_office_type_view, name='create_office-type'),
    path('offices/create', create_office_view, name='create-office'),
    path('buildings/create', create_buildings_view, name='create-building'),
]
