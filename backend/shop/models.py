"""SmartShop AI - data models (Django ORM over MySQL/SQLite)."""
from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    category = models.CharField(max_length=50, db_index=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    description = models.TextField()
    tags = models.CharField(max_length=300, blank=True)
    image = models.CharField(max_length=100)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=0)
    rating_count = models.PositiveIntegerField(default=0)
    sales = models.PositiveIntegerField(default=0)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-sales"]

    def __str__(self):
        return self.name


class Review(models.Model):
    """Customer reviews - input for the AI review summarizer."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="reviews")
    customer_name = models.CharField(max_length=100)
    rating = models.PositiveSmallIntegerField()  # 1-5
    comment = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Review {self.id} for {self.product.name}"


class Order(models.Model):
    customer_name = models.CharField(max_length=120)
    email = models.EmailField()
    address = models.TextField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, default="Confirmed")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order {self.id} by {self.customer_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)


class ChatLog(models.Model):
    session_id = models.CharField(max_length=64, db_index=True)
    user_message = models.TextField()
    bot_reply = models.TextField()
    intent = models.CharField(max_length=40)
    created_at = models.DateTimeField(auto_now_add=True)


class SearchLog(models.Model):
    session_id = models.CharField(max_length=64, db_index=True)
    query = models.TextField()
    top_score = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
