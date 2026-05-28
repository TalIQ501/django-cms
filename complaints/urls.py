from django.urls import path

from .views import (
    submit_complaint_view,
    create_complaint_categories_view,
    create_complaint_subcategories_view,
    create_complaint_types_view,
    ComplaintView,
    ComplaintCategoriesView,
    ComplaintCategoriesUpdateView,
    ComplaintCategoriesDeleteView,
    ComplaintSubCategoriesView,
    ComplaintSubCategoryUpdateView,
    ComplaintSubCategoryDeleteView,
    ComplaintTypesView,
    ComplaintTypeUpdateView,
    ComplaintTypeDeleteView
)

from .api_views import get_complaint_subcategories, get_complaint_types

app_name = 'complaints'

urlpatterns = [
    path('', ComplaintView.as_view(), name='list'),
    path('submit', submit_complaint_view, name='submit'),
    path('complaint-categories', ComplaintCategoriesView.as_view(), name='complaint-categories-list'),
    path('complaint-categories/create', create_complaint_categories_view, name='complaint-categories-create'),
    path('complaint-categories/<int:pk>/edit', ComplaintCategoriesUpdateView.as_view(), name='complaint-categories-edit'),
    path('complaint-categories/<int:pk>/delete', ComplaintCategoriesDeleteView.as_view(), name='complaint-categories-delete'),
    path('complaint-subcategories', ComplaintSubCategoriesView.as_view(), name='complaint-subcategories'),
    path('complaint-subcategories/create', create_complaint_subcategories_view, name='complaint-subcategories-create'),
    path('complaint-categories/<int:pk>/edit', ComplaintSubCategoryUpdateView.as_view(), name='complaint-subcategories-edit'),
    path('complaint-categories/<int:pk>/delete', ComplaintSubCategoryDeleteView.as_view(), name='complaint-subcategories-delete'),
    path('complaint-types', ComplaintTypesView.as_view(), name='complaint-types'),
    path('complaint-types/create', create_complaint_types_view, name='complaint-types-create'),
    path('complaint-types/<int:pk>/edit', ComplaintTypeUpdateView.as_view(), name='complaint-types-edit'),
    path('complaint-types/<int:pk>/delete', ComplaintTypeDeleteView.as_view(), name='complaint-types-delete'),

    path('api/subcategories/', get_complaint_subcategories, name="api-get-subcategories"),
    path('api/types/', get_complaint_types, name="api-get-complaint-types"),
]
