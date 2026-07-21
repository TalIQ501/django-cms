from django.urls import path

from .views import (
    submit_complaint_view,
    create_complaint_categories_view,
    create_complaint_subcategories_view,
    create_complaint_types_view,
    complaint_details_view,
    complaint_action_logs_view,
    ComplaintView,
    ComplaintCategoriesView,
    ComplaintCategoriesUpdateView,
    ComplaintCategoriesDeleteView,
    ComplaintSubCategoriesView,
    ComplaintSubCategoryUpdateView,
    ComplaintSubCategoryDeleteView,
    ComplaintTypesView,
    ComplaintTypeUpdateView,
    ComplaintTypeDeleteView,
    InboxView
)

from .api_views import (
    ComplaintCategoryList,
    ComplaintSubCategoryList,
    ComplaintTypeList,
    ComplaintDetail,
    ComplaintHistoryList,
    CommentList,
    InboxList,
)

app_name = 'complaints'

urlpatterns = [
    # Complaints Main
    path('', ComplaintView.as_view(), name='list'),
    path('details/<int:complaint_id>', complaint_details_view, name='details'),
    path('submit', submit_complaint_view, name='submit'),
    path('logs/<int:complaint_id>', complaint_action_logs_view, name='logs'),

    # Inbox
    path('inbox', InboxView.as_view(), name='inbox'),

    # Complaint Categories
    path('categories', ComplaintCategoriesView.as_view(), name='categories-list'),
    path('categories/create', create_complaint_categories_view, name='categories-create'),
    path('categories/<int:pk>/edit', ComplaintCategoriesUpdateView.as_view(), name='categories-edit'),
    path('categories/<int:pk>/delete', ComplaintCategoriesDeleteView.as_view(), name='categories-delete'),

    # Complaint Sub-Categories
    path('subcategories', ComplaintSubCategoriesView.as_view(), name='subcategories-list'),
    path('subcategories/create', create_complaint_subcategories_view, name='subcategories-create'),
    path('subcategories/<int:pk>/edit', ComplaintSubCategoryUpdateView.as_view(), name='subcategories-edit'),
    path('subcategories/<int:pk>/delete', ComplaintSubCategoryDeleteView.as_view(), name='subcategories-delete'),

    # Complaint Types
    path('types', ComplaintTypesView.as_view(), name='types-list'),
    path('types/create', create_complaint_types_view, name='types-create'),
    path('types/<int:pk>/edit', ComplaintTypeUpdateView.as_view(), name='types-edit'),
    path('types/<int:pk>/delete', ComplaintTypeDeleteView.as_view(), name='types-delete'),

    # APIs
    path('api/categories/', ComplaintCategoryList.as_view(), name='categories-api'),
    path('api/subcategories/', ComplaintSubCategoryList.as_view(), name='subcategories-api'),
    path('api/types/', ComplaintTypeList.as_view(), name='types-api'),
    path('api/complaints/', ComplaintTypeList.as_view(), name='types-api'),
    path('api/complaints/<int:pk>', ComplaintDetail.as_view(), name='details-api'),
    path('api/inbox/', InboxList.as_view(), name='inbox-api'),
    path('api/history', ComplaintHistoryList.as_view(), name='action-history-api'),
    path('api/comments', CommentList.as_view(), name='comments-api')
]
