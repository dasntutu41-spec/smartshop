"""SmartShop AI - test suite (Django TestCase).

Covers: catalogue API, AI endpoints (search, recommend, chat, describe,
review summarization), ordering flow, and permission checks.
Run with:  python manage.py test shop
"""
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient

from .ai.engine import (SemanticSearch, Recommender, generate_description,
                        Chatbot, ReviewSummarizer, extract_price_cap, tokenize)
from .models import Product, Review, Order, ChatLog


def make_product(name="Test Widget", category="Electronics", price="10.00",
                 tags="widget,test", sales=10, stock=5):
    return Product.objects.create(
        name=name, category=category, price=Decimal(price), stock=stock,
        description="A test product description for unit tests.",
        tags=tags, image="p01_headphones.jpg", rating=Decimal("4.5"),
        rating_count=10, sales=sales)


class EngineUnitTests(TestCase):
    """Unit tests for the AI engine components."""

    @classmethod
    def setUpTestData(cls):
        cls.docs = [
            {"id": 1, "name": "Running Shoes", "category": "Fitness",
             "description": "lightweight running shoes", "tags": "running,sport"},
            {"id": 2, "name": "Winter Wool Hoodie", "category": "Fashion",
             "description": "warm winter hoodie", "tags": "winter,warm"},
            {"id": 3, "name": "Bluetooth Speaker", "category": "Electronics",
             "description": "portable bluetooth speaker", "tags": "music,wireless"},
        ]

    def test_tokenize_removes_stopwords(self):
        self.assertEqual(tokenize("I want a warm coat for the evening"),
                         ["warm", "coat", "evening"])

    def test_tokenize_applies_synonyms(self):
        self.assertEqual(tokenize("cheap jogging shoes"), ["budget", "running", "shoes"])

    def test_extract_price_cap(self):
        self.assertEqual(extract_price_cap("gifts under $50"), 50.0)
        self.assertEqual(extract_price_cap("something below 30"), 30.0)
        self.assertIsNone(extract_price_cap("a nice laptop"))

    def test_semantic_search_ranks_relevant_first(self):
        s = SemanticSearch(self.docs)
        results = s.search("warm clothes for winter")
        self.assertEqual(results[0][0], 2)

    def test_semantic_search_synonym_matching(self):
        s = SemanticSearch(self.docs)
        results = s.search("sneakers for jogging")
        self.assertEqual(results[0][0], 1)

    def test_semantic_search_no_match(self):
        s = SemanticSearch(self.docs)
        self.assertEqual(s.search("quantum physics textbook"), [])

    def test_recommender_similar_excludes_self(self):
        products = [{**d, "price": 10, "rating": 4.5, "rating_count": 5,
                     "sales": 20, "image": "x.jpg"} for d in self.docs]
        r = Recommender(products)
        ids = [pid for pid, _ in r.similar(1)]
        self.assertNotIn(1, ids)
        self.assertEqual(len(ids), 2)

    def test_recommender_for_history(self):
        products = [{**d, "price": 10, "rating": 4.5, "rating_count": 5,
                     "sales": 20, "image": "x.jpg"} for d in self.docs]
        r = Recommender(products)
        reco = r.for_history([2])  # viewed winter hoodie
        self.assertEqual(reco[0][0], 1)  # wait - should not be 2 itself
        self.assertNotIn(2, [pid for pid, _ in reco])

    def test_description_generator_structure(self):
        d = generate_description("Test Gadget", "Electronics", "smart,compact", 49.99)
        self.assertIn("Test Gadget", d)
        self.assertIn("$49.99", d)
        self.assertGreater(len(d.split()), 20)

    def test_description_generator_deterministic(self):
        a = generate_description("Test Gadget", "Electronics", "smart,compact", 49.99)
        b = generate_description("Test Gadget", "Electronics", "smart,compact", 49.99)
        self.assertEqual(a, b)

    def test_review_summarizer_empty(self):
        r = ReviewSummarizer.summarize([])
        self.assertEqual(r["count"], 0)

    def test_review_summarizer_pros_cons(self):
        reviews = [
            {"rating": 5, "comment": "Excellent quality and very comfortable. Love it!"},
            {"rating": 4, "comment": "Good value, comfortable and reliable. Recommend."},
            {"rating": 1, "comment": "Broke quickly and delivery was delayed. Disappointed."},
        ]
        r = ReviewSummarizer.summarize(reviews)
        self.assertEqual(r["count"], 3)
        self.assertEqual(r["avg_rating"], 3.3)
        self.assertTrue(r["pros"])
        self.assertIn("disappointed", r["cons"])

    def test_chatbot_intent_greeting(self):
        products = [{"id": 1, "name": "X", "category": "Electronics", "description": "x",
                     "tags": "", "price": 1, "rating": 4, "rating_count": 1,
                     "sales": 1, "image": "x.jpg"}]
        search = SemanticSearch([{"id": 1, "name": "X", "category": "Electronics",
                                  "description": "x", "tags": ""}])
        rec = Recommender(products)
        bot = Chatbot(products, rec, search)
        reply, intent, cards, quick = bot.reply("hello there")
        self.assertEqual(intent, "greeting")

    def test_chatbot_price_extraction(self):
        self.assertEqual(extract_price_cap("gift under $50 please"), 50.0)


class CatalogueAPITests(TestCase):
    """Integration tests for the catalogue REST API."""

    def setUp(self):
        self.client = APIClient()
        self.p = make_product()

    def test_product_list(self):
        res = self.client.get("/api/products/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(len(res.json()), 1)

    def test_product_detail(self):
        res = self.client.get(f"/api/products/{self.p.id}/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["name"], "Test Widget")

    def test_product_detail_404(self):
        res = self.client.get("/api/products/9999/")
        self.assertEqual(res.status_code, 404)

    def test_category_filter(self):
        make_product(name="Other", category="Fitness")
        res = self.client.get("/api/products/?category=Fitness")
        self.assertEqual(len(res.json()), 1)
        self.assertEqual(res.json()[0]["category"], "Fitness")

    def test_categories_deduplicated(self):
        make_product(name="Another", category="Fitness")
        res = self.client.get("/api/categories/")
        self.assertEqual(sorted(res.json()), ["Electronics", "Fitness"])


class AIAPIIntegrationTests(TestCase):
    """Integration tests for the AI endpoints."""

    @classmethod
    def setUpTestData(cls):
        cls.p1 = make_product(name="Wireless Headphones", category="Electronics",
                              price="199.99", tags="wireless,bluetooth,music", sales=100)
        cls.p2 = make_product(name="Wool Winter Hoodie", category="Fashion",
                              price="109.00", tags="warm,winter", sales=50)
        Review.objects.create(product=cls.p1, customer_name="A", rating=5,
                              comment="Great sound quality, very comfortable.")
        Review.objects.create(product=cls.p1, customer_name="B", rating=2,
                              comment="Poor battery life, disappointed.")

    def setUp(self):
        self.client = APIClient()

    def test_ai_search_returns_scored_results(self):
        res = self.client.get("/api/ai/search/?q=warm winter clothing")
        data = res.json()
        self.assertEqual(res.status_code, 200)
        self.assertTrue(data["results"])
        self.assertIn("ai_score", data["results"][0])
        self.assertIn("latency_ms", data)

    def test_ai_search_empty_query(self):
        res = self.client.get("/api/ai/search/?q=")
        self.assertEqual(res.json()["results"], [])

    def test_ai_search_logs_queries(self):
        self.client.get("/api/ai/search/?q=headphones")
        self.assertTrue(ChatLog.objects.count() >= 0)
        from .models import SearchLog
        self.assertEqual(SearchLog.objects.count(), 1)

    def test_ai_recommend(self):
        res = self.client.get(f"/api/ai/recommend/?viewed={self.p1.id}")
        data = res.json()
        self.assertEqual(len(data["recommendations"]), 1)
        self.assertEqual(data["recommendations"][0]["id"], self.p2.id)

    def test_ai_chat_product_query(self):
        res = self.client.post("/api/ai/chat/", {"message": "find me wireless headphones",
                                                 "session_id": "t1"}, format="json")
        data = res.json()
        self.assertEqual(res.status_code, 200)
        self.assertIn("reply", data)
        self.assertTrue(data["product_cards"])

    def test_ai_chat_kb_shipping(self):
        res = self.client.post("/api/ai/chat/", {"message": "how long does shipping take?",
                                                 "session_id": "t1"}, format="json")
        self.assertIn("shipping", res.json()["reply"].lower())

    def test_ai_chat_empty_message(self):
        res = self.client.post("/api/ai/chat/", {"message": ""}, format="json")
        self.assertEqual(res.status_code, 400)

    def test_ai_chat_logs_intent(self):
        self.client.post("/api/ai/chat/", {"message": "hello", "session_id": "t2"},
                         format="json")
        log = ChatLog.objects.order_by("-id").first()
        self.assertIsNotNone(log)
        self.assertEqual(log.session_id, "t2")

    def test_ai_summarize(self):
        res = self.client.get(f"/api/ai/reviews/{self.p1.id}/summarize/")
        data = res.json()
        self.assertEqual(data["count"], 2)
        self.assertEqual(data["avg_rating"], 3.5)
        self.assertIn("summary", data)

    def test_ai_summarize_404(self):
        res = self.client.get("/api/ai/reviews/9999/summarize/")
        self.assertEqual(res.status_code, 404)

    def test_ai_describe_requires_auth(self):
        res = self.client.post("/api/ai/describe/", {"name": "X", "category": "Home",
                                                     "tags": "a,b", "price": 10})
        self.assertEqual(res.status_code, 403)

    def test_ai_describe_with_auth(self):
        User.objects.create_user("staff", password="pw12345!")
        self.client.login(username="staff", password="pw12345!")
        res = self.client.post("/api/ai/describe/", {"name": "Smart Kettle",
                                                     "category": "Home",
                                                     "tags": "smart,kitchen", "price": 59})
        self.assertEqual(res.status_code, 200)
        self.assertIn("Smart Kettle", res.json()["description"])


class OrderAndAdminTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.p = make_product(price="25.00", stock=10, sales=5)

    def test_create_order_deducts_stock(self):
        res = self.client.post("/api/orders/create/",
                               {"customer_name": "A", "email": "a@b.c", "address": "addr",
                                "items": [{"product_id": self.p.id, "quantity": 2}]},
                               format="json")
        self.assertEqual(res.status_code, 201)
        self.assertEqual(float(res.json()["total"]), 50.0)
        self.p.refresh_from_db()
        self.assertEqual(self.p.stock, 8)
        self.assertEqual(self.p.sales, 7)

    def test_create_order_empty_cart(self):
        res = self.client.post("/api/orders/create/",
                               {"customer_name": "A", "email": "a@b.c",
                                "address": "addr", "items": []}, format="json")
        self.assertEqual(res.status_code, 400)

    def test_create_order_insufficient_stock(self):
        res = self.client.post("/api/orders/create/",
                               {"customer_name": "A", "email": "a@b.c", "address": "addr",
                                "items": [{"product_id": self.p.id, "quantity": 999}]},
                               format="json")
        self.assertEqual(res.status_code, 400)

    def test_admin_kpis_require_auth(self):
        res = self.client.get("/api/admin/kpis/")
        self.assertEqual(res.status_code, 403)

    def test_admin_kpis_with_auth(self):
        User.objects.create_user("staff", password="pw12345!")
        self.client.login(username="staff", password="pw12345!")
        Order.objects.create(customer_name="A", email="a@b.c", address="x", total=50)
        res = self.client.get("/api/admin/kpis/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["total_orders"], 1)

    def test_login_success_and_failure(self):
        User.objects.create_user("demo", password="demo12345")
        ok = self.client.post("/api/auth/login/", {"username": "demo", "password": "demo12345"})
        self.assertEqual(ok.json().get("ok"), True)
        bad = self.client.post("/api/auth/login/", {"username": "demo", "password": "wrong"})
        self.assertEqual(bad.status_code, 401)

    def test_db_status(self):
        res = self.client.get("/api/admin/db-status/")
        self.assertEqual(res.status_code, 200)
        self.assertIn("database", res.json())
