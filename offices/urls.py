from django.urls import path
from .views import (
    create_office_type_view, 
    create_office_view, 
    create_buildings_view, 
    OfficesView, 
    OfficeUpdateView, 
    OfficeDeleteView, 
    OfficeTypesView,
    OfficeTypeUpdateView,
    OfficeTypeDeleteView,
    BuildingsView,
    BuildingUpdateView,
    BuildingDeleteView
)

app_name = 'offices'

urlpatterns = [
    path('', OfficesView.as_view(), name='offices'),
    path('create', create_office_view, name='create-office'),
    path('<uuid:pk>/edit', OfficeUpdateView.as_view(), name='office-edit'),
    path('<uuid:pk>/delete', OfficeDeleteView.as_view(), name='office-delete'),
    path('office-types/', OfficeTypesView.as_view(), name='office-types'),
    path('office-types/create', create_office_type_view, name='create_office-type'),
    path('office-types/<int:pk>/edit', OfficeTypeUpdateView.as_view(), name='office-type-edit'),
    path('office-types/<int:pk>/delete', OfficeTypeDeleteView.as_view(), name='office-type-delete'),
    path('buildings', BuildingsView.as_view(), name='buildings'),
    path('buildings/create', create_buildings_view, name='create-building'),
    path('buildings/<int:pk>/edit', BuildingUpdateView.as_view(), name='building-edit'),
    path('buildings/<int:pk>/delete', BuildingDeleteView.as_view(), name='building-delete'),
]
