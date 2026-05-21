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
    path('', OfficesView.as_view(), name='offices-list'),
    path('create', create_office_view, name='offices-create'),
    path('<uuid:pk>/edit', OfficeUpdateView.as_view(), name='offices-edit'),
    path('<uuid:pk>/delete', OfficeDeleteView.as_view(), name='offices-delete'),
    path('office-types/', OfficeTypesView.as_view(), name='office-types-list'),
    path('office-types/create', create_office_type_view, name='office-types-create'),
    path('office-types/<int:pk>/edit', OfficeTypeUpdateView.as_view(), name='office-types-edit'),
    path('office-types/<int:pk>/delete', OfficeTypeDeleteView.as_view(), name='office-types-delete'),
    path('buildings', BuildingsView.as_view(), name='buildings-list'),
    path('buildings/create', create_buildings_view, name='buildings-create'),
    path('buildings/<int:pk>/edit', BuildingUpdateView.as_view(), name='buildings-edit'),
    path('buildings/<int:pk>/delete', BuildingDeleteView.as_view(), name='buildings-delete'),
]
