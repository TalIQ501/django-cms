from django.urls import path
from .views import (
    create_office_type_view, 
    create_office_view, 
    create_office_allocation_view,
    create_buildings_view, 
    OfficesView, 
    OfficeUpdateView, 
    OfficeDeleteView,
    OfficeAllocationsView,
    OfficeAllocationsUpdateView,
    OfficeAllocationsDeleteView,
    OfficeTypeDeleteView,
    OfficeTypesView,
    OfficeTypeUpdateView,
    OfficeTypeDeleteView,
    BuildingsView,
    BuildingUpdateView,
    BuildingDeleteView
)

from .api_views import get_office_allocations_api

app_name = 'offices'

urlpatterns = [
    # Offices
    path('', OfficesView.as_view(), name='list'),
    path('create', create_office_view, name='create'),
    path('<int:pk>/edit', OfficeUpdateView.as_view(), name='edit'),
    path('<int:pk>/delete', OfficeDeleteView.as_view(), name='delete'),

    # Office Allocations
    path('allocations', OfficeAllocationsView.as_view(), name='allocations-list'),
    path('allocations/create', create_office_allocation_view, name='allocations-create'),
    path('allocations/<int:pk>/edit', OfficeAllocationsUpdateView.as_view(), name='allocations-edit'),
    path('alloacations/<int:pk>/delete', OfficeAllocationsDeleteView.as_view(), name='allocations-delete'),

    # Office Types
    path('types/', OfficeTypesView.as_view(), name='types-list'),
    path('types/create', create_office_type_view, name='types-create'),
    path('types/<int:pk>/edit', OfficeTypeUpdateView.as_view(), name='types-edit'),
    path('types/<int:pk>/delete', OfficeTypeDeleteView.as_view(), name='types-delete'),
    path('buildings', BuildingsView.as_view(), name='buildings-list'),

    # Buildings
    path('buildings/create', create_buildings_view, name='buildings-create'),
    path('buildings/<int:pk>/edit', BuildingUpdateView.as_view(), name='buildings-edit'),
    path('buildings/<int:pk>/delete', BuildingDeleteView.as_view(), name='buildings-delete'),

    # API Views
    path('api/allocations/', get_office_allocations_api, name='allocations-api')
]
