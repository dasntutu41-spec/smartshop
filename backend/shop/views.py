"""DRF API views + AI endpoints for SmartShop AI."""
import logging
import time

import numpy as np
from django.contrib.auth import authenticate, login, logout
from django.db.models import Sum, Count, Avg, F, DecimalField, ExpressionWrapper
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import ensure_csrf_cookie, csrf_exempt
from django.views.decorators.http import require_POST
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response

from .models import Product, Review, Order, OrderItem, ChatLog, SearchLog
from .serializers import (ProductSerializer, ReviewSerializer, OrderSerializer,
                          ChatLogSerializer, SearchLogSerializer)
from .ai.engine import (SemanticSearch, Recommender, generate_description,
                        Chatbot, ReviewSummarizer)

logger = logging.getLogger("shop.ai")

# Module-level singletons rebuilt on demand (kept in memory per-process)
_cache = {"engine_built_at": 0, "search": None, "recommender": None, "chatbot": None}


def get_engine():
    """Build (or reuse) the AI engine over the current product catalogue."""
    latest = Product.objects.order_by("-id").first()
    stamp = latest.id if latest else 0
    if _cache["search"] is None or _cache["engine_built_at"] != stamp:
        products = list(Product.objects.filter(active=True))
        docs = [{"id": p.id, "name": p.name, "category": p.category,
                 "description": p.description, "tags": p.tags} for p in products]
        search = SemanticSearch(docs)
        prod_dicts = [{"id": p.id, "name": p.name, "category": p.category,
                       "description": p.description, "tags": p.tags,
                       "price": float(p.price), "rating": float(p.rating),
                       "rating_count": p.rating_count, "sales": p.sales,
                       "image": p.image} for p in products]
        recommender = Recommender(prod_dicts)
        chatbot = Chatbot(prod_dicts, recommender, search)
        _cache.update(engine_built_at=stamp, search=search,
                      recommender=recommender, chatbot=chatbot)
        logger.info("AI engine rebuilt over %d products", len(products))
    return _cache


def _product_dicts():
    products = Product.objects.filter(active=True)
    return [{"id": p.id, "name": p.name, "category": p.category,
             "description": p.description, "tags": p.tags,
             "price": float(p.price), "rating": float(p.rating),
             "rating_count": p.rating_count, "sales": p.sales, "image": p.image}
            for p in products]


# ------------------------------------------------------------------ catalogue

@api_view(["GET"])
def product_list(request, format=None):
    qs = Product.objects.filter(active=True)
    category = request.query_params.get("category")
    if category and category != "All":
        qs = qs.filter(category=category)
    return Response(ProductSerializer(qs, many=True).data)


@api_view(["GET"])
def product_detail(request, pk, format=None):
    try:
        p = Product.objects.get(pk=pk, active=True)
    except Product.DoesNotExist:
        return Response({"error": "Product not found"}, status=404)
    data = ProductSerializer(p).data
    data["reviews"] = ReviewSerializer(p.reviews.all(), many=True).data
    return Response(data)


@api_view(["GET"])
def categories(request, format=None):
    cats = list(Product.objects.filter(active=True).order_by()
                .values_list("category", flat=True).distinct())
    return Response(cats)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_product(request):
    ser = ProductSerializer(data=request.data)
    if ser.is_valid():
        ser.save()
        _cache["search"] = None  # force engine rebuild
        return Response(ser.data, status=201)
    return Response(ser.errors, status=400)


# ------------------------------------------------------------------- AI APIs

@api_view(["GET"])
def ai_search(request, format=None):
    q = request.query_params.get("q", "").strip()
    if not q:
        return Response({"query": q, "results": []})
    engine = get_engine()
    t0 = time.perf_counter()
    scored = engine["search"].search(q, top_k=10)
    top = {"id": 0, "name": "", "score": 0.0}
    out = []
    prod_by_id = {p.id: p for p in Product.objects.filter(active=True)}
    for pid, score in scored:
        p = prod_by_id.get(pid)
        if not p:
            continue
        if top["id"] == 0:
            top = {"id": p.id, "name": p.name, "score": score}
        out.append({**ProductSerializer(p).data, "ai_score": score})
    ms = round((time.perf_counter() - t0) * 1000, 1)
    SearchLog.objects.create(session_id=request.query_params.get("sid", ""),
                             query=q, top_score=top["score"])
    logger.info("ai_search q=%r results=%d latency_ms=%s", q, len(out), ms)
    return Response({"query": q, "results": out, "latency_ms": ms, "top": top})


@api_view(["GET"])
def ai_recommend(request, format=None):
    viewed = [int(v) for v in request.query_params.get("viewed", "").split(",") if v.strip().isdigit()]
    engine = get_engine()
    scored = engine["recommender"].for_history(viewed, top_k=4)
    prod_by_id = {p.id: p for p in Product.objects.filter(active=True)}
    out = []
    for pid, score in scored:
        p = prod_by_id.get(pid)
        if p:
            out.append({**ProductSerializer(p).data, "ai_score": score})
    return Response({"based_on": viewed, "recommendations": out})


@api_view(["POST"])
def ai_chat(request):
    message = (request.data.get("message") or "").strip()
    session_id = request.data.get("session_id", "")
    if not message:
        return Response({"error": "Empty message"}, status=400)
    engine = get_engine()
    text, intent, cards, quick = engine["chatbot"].reply(message)
    ChatLog.objects.create(session_id=session_id, user_message=message,
                           bot_reply=text, intent=intent)
    return Response({"reply": text, "intent": intent, "product_cards": cards,
                     "quick_replies": quick})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def ai_describe(request):
    name = request.data.get("name", "").strip()
    category = request.data.get("category", "Home").strip()
    tags = request.data.get("tags", "")
    price = request.data.get("price") or 0
    try:
        price = float(price)
    except (TypeError, ValueError):
        price = 0.0
    if not name:
        return Response({"error": "Product name is required"}, status=400)
    description = generate_description(name, category, tags, price)
    logger.info("ai_describe name=%r category=%r", name, category)
    return Response({"name": name, "category": category, "description": description})


@api_view(["GET"])
def ai_summarize_reviews(request, pk, format=None):
    try:
        p = Product.objects.get(pk=pk)
    except Product.DoesNotExist:
        return Response({"error": "Product not found"}, status=404)
    reviews = [{"rating": r.rating, "comment": r.comment} for r in p.reviews.all()]
    result = ReviewSummarizer.summarize(reviews)
    logger.info("ai_summarize product=%d reviews=%d", p.id, len(reviews))
    return Response({**result, "product": p.name})


# --------------------------------------------------------------------- auth

@ensure_csrf_cookie
def csrf(request):
    return JsonResponse({"detail": "CSRF cookie set"})


@require_POST
def login_view(request):
    username = request.POST.get("username", "")
    password = request.POST.get("password", "")
    user = authenticate(request, username=username, password=password)
    if user is not None:
        login(request, user)
        return JsonResponse({"ok": True, "username": user.username})
    return JsonResponse({"ok": False, "error": "Invalid credentials"}, status=401)


def logout_view(request):
    logout(request)
    return JsonResponse({"ok": True})


def me(request):
    if request.user.is_authenticated:
        return JsonResponse({"authenticated": True, "username": request.user.username})
    return JsonResponse({"authenticated": False})


# ------------------------------------------------------------------- orders

@api_view(["POST"])
def create_order(request):
    data = request.data
    items = data.get("items", [])
    if not items:
        return Response({"error": "Cart is empty"}, status=400)
    order = Order.objects.create(
        customer_name=data.get("customer_name", "Guest"),
        email=data.get("email", ""),
        address=data.get("address", ""),
        total=0,
    )
    total = 0.0
    for it in items:
        try:
            p = Product.objects.get(pk=it["product_id"], active=True)
        except (Product.DoesNotExist, KeyError, TypeError):
            order.delete()
            return Response({"error": f"Invalid product in cart"}, status=400)
        qty = max(1, int(it.get("quantity", 1)))
        if p.stock < qty:
            order.delete()
            return Response({"error": f"Insufficient stock for {p.name}"}, status=400)
        OrderItem.objects.create(order=order, product=p, quantity=qty, unit_price=p.price)
        p.stock -= qty
        p.sales += qty
        p.save(update_fields=["stock", "sales"])
        total += float(p.price) * qty
    order.total = round(total, 2)
    order.save()
    logger.info("order created id=%d total=%.2f items=%d", order.id, total, len(items))
    return Response(OrderSerializer(order).data, status=201)


@api_view(["GET"])
def order_list(request, format=None):
    return Response(OrderSerializer(Order.objects.order_by("-id")[:20], many=True).data)


# -------------------------------------------------------------------- admin

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_kpis(request, format=None):
    rev = ExpressionWrapper(F("price") * F("sales"),
                            output_field=DecimalField(max_digits=12, decimal_places=2))
    qs = Product.objects.annotate(rev=rev)
    agg = qs.aggregate(revenue=Sum("rev"))
    revenue = float(agg["revenue"] or 0)
    by_cat = (qs.values("category")
              .annotate(sales=Sum("sales"), revenue=Sum("rev"))
              .order_by("-sales"))
    top_products = (Product.objects.values("id", "name", "sales", "price")
                    .order_by("-sales")[:5])
    intent_stats = (ChatLog.objects.values("intent")
                    .annotate(n=Count("id")).order_by("-n"))
    avg_order = Order.objects.aggregate(v=Avg("total"))["v"] or 0
    return Response({
        "total_revenue": round(revenue, 2),
        "total_orders": Order.objects.count(),
        "total_products": Product.objects.count(),
        "chat_sessions": ChatLog.objects.values("session_id").distinct().count(),
        "avg_order_value": round(float(avg_order), 2),
        "sales_by_category": [{"category": r["category"], "sales": r["sales"],
                               "revenue": round(float(r["revenue"] or 0), 2)} for r in by_cat],
        "top_products": [{"id": r["id"], "name": r["name"], "sales": r["sales"],
                          "price": float(r["price"])} for r in top_products],
        "chatbot_intents": [{"intent": r["intent"], "count": r["n"]} for r in intent_stats],
    })


@api_view(["GET"])
def db_status(request, format=None):
    """Returns the active database engine - evidence that MySQL is in use."""
    return Response({"database": connection.settings_dict["ENGINE"],
                     "name": str(connection.settings_dict["NAME"]),
                     "host": connection.settings_dict.get("HOST", ""),
                     "vendor": connection.vendor})
