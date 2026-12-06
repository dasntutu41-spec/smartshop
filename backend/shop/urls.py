from django.urls import path
from rest_framework.urlpatterns import format_suffix_patterns
from . import views

urlpatterns = [
    # catalogue
    path("products/", views.product_list, name="product-list"),
    path("products/<int:pk>/", views.product_detail, name="product-detail"),
    path("categories/", views.categories, name="categories"),
    path("products/create/", views.create_product, name="product-create"),
    # AI endpoints
    path("ai/search/", views.ai_search, name="ai-search"),
    path("ai/recommend/", views.ai_recommend, name="ai-recommend"),
    path("ai/chat/", views.ai_chat, name="ai-chat"),
    path("ai/describe/", views.ai_describe, name="ai-describe"),
    path("ai/reviews/<int:pk>/summarize/", views.ai_summarize_reviews, name="ai-summarize"),
    # auth
    path("auth/csrf/", views.csrf, name="auth-csrf"),
    path("auth/login/", views.login_view, name="auth-login"),
    path("auth/logout/", views.logout_view, name="auth-logout"),
    path("auth/me/", views.me, name="auth-me"),
    # orders
    path("orders/", views.order_list, name="order-list"),
    path("orders/create/", views.create_order, name="order-create"),
    # admin analytics
    path("admin/kpis/", views.admin_kpis, name="admin-kpis"),
    path("admin/db-status/", views.db_status, name="db-status"),
]

urlpatterns = format_suffix_patterns(urlpatterns)
