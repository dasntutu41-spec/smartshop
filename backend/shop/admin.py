from django.contrib import admin
from .models import Product, Review, Order, OrderItem, ChatLog, SearchLog

admin.site.site_header = "SmartShop AI Administration"
admin.site.site_title = "SmartShop AI"
admin.site.index_title = "Catalogue & AI management"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "stock", "sales", "rating")
    list_filter = ("category",)
    search_fields = ("name", "tags")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "customer_name", "rating", "created_at")
    list_filter = ("rating",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("id", "customer_name", "total", "status", "created_at")


admin.site.register(OrderItem)
admin.site.register(ChatLog)
admin.site.register(SearchLog)
