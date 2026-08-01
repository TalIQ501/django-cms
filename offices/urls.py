from django.urls import path
from .views import (
    create_office_view, 
    create_office_allocation_view,
    OfficesView, 
    OfficeUpdateView, 
    OfficeDeleteView,
    OfficeAllocationsView,
    OfficeAllocationsUpdateView,
    OfficeAllocationsDeleteView
)

from .api_views import (
    OfficeList,
    OfficeCreate,
    OfficeUpdate,
    OfficeDelete,
    FloorList,
    OfficeAllocationList,
    OfficeAllocationCreate,
    OfficeAllocationUpdate,
    OfficeAllocationDelete
)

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

    # API Views
    path('api/offices/', OfficeList.as_view()),
    path('api/offices/create/', OfficeCreate.as_view()),
    path('api/offices/<int:pk>/edit/', OfficeUpdate.as_view()),
    path('api/offices/<int:pk>/delete/', OfficeDelete.as_view()),

    path('api/offices/floors', FloorList.as_view()),

    path('api/allocations/', OfficeAllocationList.as_view()),
    path('api/allocations/create/', OfficeAllocationCreate.as_view()),
    path('api/allocations/<int:pk>/edit/', OfficeAllocationUpdate.as_view()),
    path('api/allocations/<int:pk>/delete/', OfficeAllocationDelete.as_view()),
]
