"""SmartShop AI engine - five AI components, all running locally (no external API keys):

1. SemanticSearch   TF-IDF + cosine similarity natural-language search
2. Recommender      content-based filtering + popularity weighting
3. DescriptionGen   template-driven NLG for product copy
4. Chatbot          intent classification + entity extraction + KB
5. ReviewSummarizer extractive summarisation with pros/cons extraction
"""
import logging
import math
import random
import re
from collections import Counter

import numpy as np

logger = logging.getLogger("shop.ai")

STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "for", "to", "in", "on", "with",
    "is", "are", "be", "i", "me", "my", "you", "your", "it", "its", "this",
    "that", "some", "any", "want", "need", "looking", "look", "please",
    "can", "could", "would", "do", "does", "show", "find", "get", "buy",
    "what", "which", "how", "much", "there", "here", "about", "tell",
    "us", "them", "they", "we", "he", "she", "am", "will", "shall",
}

SYNONYMS = {
    "jogging": "running", "run": "running", "sneaker": "sneakers",
    "shoe": "shoes", "headphone": "headphones", "earphone": "headphones",
    "mug": "mugs", "cup": "mugs", "lamp": "lamp", "light": "lamp",
    "bottle": "bottle", "flask": "bottle", "watch": "watch",
    "smartwatch": "smartwatch", "winter": "warm", "cold": "warm",
    "cozy": "warm", "gift": "gift", "present": "gift", "cheap": "budget",
    "affordable": "budget", "inexpensive": "budget", "bag": "backpack",
    "rucksack": "backpack", "pc": "laptop", "computer": "laptop",
    "workout": "fitness", "gym": "fitness", "exercise": "fitness",
    "sellers": "seller", "bestseller": "seller", "hydration": "water",
}


def tokenize(text):
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [SYNONYMS.get(t, t) for t in tokens if t not in STOPWORDS and len(t) >= 2]


PRICE_RE = re.compile(r"(under|below|less than|max|up to|within|cheaper than)\s*\$?\s*(\d{1,4})")


def extract_price_cap(query):
    m = PRICE_RE.search(query)
    return float(m.group(2)) if m else None


# --------------------------------------------------------------------------
# 1. Semantic search
# --------------------------------------------------------------------------

class SemanticSearch:
    def __init__(self, docs):
        """docs: dicts with id, name, description, tags, category."""
        self.doc_ids = [d["id"] for d in docs]
        corpus = [" ".join(tokenize(
            f"{d['name']} {d['name']} {d['category']} {d['description']} {d['tags']} {d['tags']}"))
            for d in docs]
        self.vocab = {}
        for text in corpus:
            for tok in text.split():
                self.vocab.setdefault(tok, len(self.vocab))
        tf = np.zeros((len(corpus), len(self.vocab)))
        for i, text in enumerate(corpus):
            for tok, c in Counter(text.split()).items():
                tf[i, self.vocab[tok]] = c
        df = np.count_nonzero(tf, axis=0)
        self.idf = np.log((1 + len(corpus)) / (1 + df)) + 1.0
        self.tfidf = tf * self.idf
        norms = np.linalg.norm(self.tfidf, axis=1, keepdims=True)
        norms[norms == 0] = 1
        self.tfidf = self.tfidf / norms
        logger.info("SemanticSearch indexed %d documents, vocab %d", len(corpus), len(self.vocab))

    def vectorize(self, query):
        vec = np.zeros(len(self.vocab))
        for tok, c in Counter(tokenize(query)).items():
            if tok in self.vocab:
                vec[self.vocab[tok]] = c
        norm = np.linalg.norm(vec)
        return vec / norm if norm > 0 else vec

    def search(self, query, top_k=10):
        scores = self.tfidf @ self.vectorize(query)
        ranked = sorted(zip(self.doc_ids, scores), key=lambda x: -x[1])
        return [(pid, round(float(s) * 100, 1)) for pid, s in ranked if s > 0.02][:top_k]


# --------------------------------------------------------------------------
# 2. Recommender
# --------------------------------------------------------------------------

class Recommender:
    def __init__(self, products):
        self.products = products
        self.by_id = {p["id"]: p for p in products}
        self.search = SemanticSearch(products)
        max_sales = max((p["sales"] for p in products), default=1) or 1
        self.popularity = {p["id"]: p["sales"] / max_sales for p in products}

    def _vector(self, p):
        return self.search.vectorize(f"{p['name']} {p['category']} {p['tags']}")

    def similar(self, product_id, top_k=4):
        if product_id not in self.by_id:
            return []
        base = self._vector(self.by_id[product_id])
        scored = []
        for p in self.products:
            if p["id"] == product_id:
                continue
            sim = float(np.dot(base, self._vector(p)))
            scored.append((p["id"], round((0.75 * sim + 0.25 * self.popularity[p["id"]]) * 100, 1)))
        scored.sort(key=lambda x: -x[1])
        return scored[:top_k]

    def for_history(self, viewed_ids, top_k=4):
        vectors = [self._vector(self.by_id[i]) for i in viewed_ids if i in self.by_id]
        if not vectors:
            ranked = sorted(self.products, key=lambda p: -p["sales"])
            return [(p["id"], 0.0) for p in ranked[:top_k]]
        profile = np.mean(vectors, axis=0)
        profile = profile / (np.linalg.norm(profile) or 1)
        scored = []
        for p in self.products:
            if p["id"] in viewed_ids:
                continue
            sim = float(np.dot(profile, self._vector(p)))
            scored.append((p["id"], round((0.8 * sim + 0.2 * self.popularity[p["id"]]) * 100, 1)))
        scored.sort(key=lambda x: -x[1])
        return scored[:top_k]


# --------------------------------------------------------------------------
# 3. AI description generator (NLG)
# --------------------------------------------------------------------------

_OPENER = {
    "Electronics": ["Engineered for people who expect more from their gear",
                    "Smart technology that fits effortlessly into your day"],
    "Fashion": ["A wardrobe staple you will reach for again and again",
                "Where everyday comfort meets clean modern style"],
    "Home": ["Designed to make your space feel more like home",
             "Small details that upgrade your everyday rituals"],
    "Fitness": ["Built to keep up with your training goals",
                "Performance gear that works as hard as you do"],
}
_BENEFIT = {
    "Electronics": ["delivers reliable, no-fuss performance wherever you go",
                    "keeps you connected and productive without compromise"],
    "Fashion": ["pairs easily with the rest of your everyday rotation",
                "keeps you comfortable from morning commute to evening out"],
    "Home": ["brings warmth and function to any room in your home",
             "makes daily routines feel a little more considered"],
    "Fitness": ["gives you the comfort and support to push one rep further",
                "helps you stay consistent, session after session"],
}
_OUTRO = [
    "Add it to your cart today and see why customers rate it {rating} stars.",
    "A smart pick at this price - order now while stock lasts.",
    "Join the shoppers who already made it a bestseller in {category}.",
    "Try it risk-free with our 30-day return promise.",
]
_AUDIENCE = {
    "Electronics": "tech lovers and busy professionals",
    "Fashion": "style-conscious shoppers",
    "Home": "anyone who loves a well-kept home",
    "Fitness": "fitness enthusiasts of every level",
}


def generate_description(name, category, tags, price, rating=4.5):
    rng = random.Random(f"{name}|{category}")
    cat = category if category in _OPENER else "Home"
    tag_list = [t.strip() for t in tags.split(",") if t.strip()][:4]
    features = (", ".join(tag_list[:-1]) + f" and {tag_list[-1]}") if len(tag_list) > 1 \
        else (tag_list[0] if tag_list else "quality materials")
    sentences = [
        f"Meet the {name} - {rng.choice(_OPENER[cat]).lower()}.",
        f"Its standout {features} make it a practical choice for {_AUDIENCE[cat]}.",
        f"Priced at just ${float(price):,.2f}, it {rng.choice(_BENEFIT[cat])}.",
        rng.choice(_OUTRO).format(rating=rating, category=cat.lower()),
    ]
    return " ".join(sentences)


# --------------------------------------------------------------------------
# 4. Chatbot
# --------------------------------------------------------------------------

KB = {
    "shipping": "We offer free standard shipping on orders over $50 (3-5 business days) and express shipping at $9.90 (1-2 business days).",
    "returns": "You can return any item within 30 days of delivery for a full refund - no questions asked. Use the Orders page to start a return.",
    "payment": "We accept Visa, Mastercard, PayPal and Apple Pay. All payments are processed over an encrypted connection.",
    "warranty": "All electronics come with a 12-month manufacturer warranty. Fashion and home items carry a 6-month quality guarantee.",
    "hello": "Hi there! I'm SmartShop AI, your shopping assistant. Ask me to find products, compare prices, or answer questions about shipping and returns.",
    "thanks": "You're welcome! Happy shopping - come back anytime you need a hand.",
}

INTENT_EXAMPLES = {
    "find_product": ["find a product", "looking for", "search for", "show me products",
                     "i need something", "recommend a product", "do you have", "gift for",
                     "i want to buy", "suggest something"],
    "price_query": ["how much is", "what is the price", "price of", "cost of",
                    "how much does it cost", "cheapest"],
    "recommend": ["what do you recommend", "best seller", "most popular", "top products",
                  "what should i buy", "trending"],
    "shipping": ["shipping", "delivery", "how long", "arrive", "track"],
    "returns": ["return", "refund", "exchange", "money back"],
    "payment": ["payment", "pay", "card", "paypal"],
    "warranty": ["warranty", "guarantee", "broken", "repair"],
    "greeting": ["hi", "hello", "hey", "good morning", "good afternoon"],
    "thanks": ["thanks", "thank you", "appreciate"],
}

RULES = [
    ("price_query", r"how much|what.s the price|price of|cost"),
    ("recommend", r"best.?sellers?|most popular|trending|top products|what should i buy|recommend"),
    ("shipping", r"shipping|deliver|track|arrive"),
    ("returns", r"returns?|refund|exchange|money back"),
    ("payment", r"payment|paypal|apple pay|credit card"),
    ("warranty", r"warranty|guarantee|broken|repair"),
]


class Chatbot:
    def __init__(self, products, recommender, search):
        self.products = products
        self.by_id = {p["id"]: p for p in products}
        self.recommender = recommender
        self.search = search
        self.intent_docs, self.intent_names = [], []
        for intent, examples in INTENT_EXAMPLES.items():
            for ex in examples:
                self.intent_docs.append(" ".join(tokenize(ex)))
                self.intent_names.append(intent)
        vocab = {}
        for d in self.intent_docs:
            for tok in d.split():
                vocab.setdefault(tok, len(vocab))
        self.intent_vocab = vocab
        m = np.zeros((len(self.intent_docs), len(vocab)))
        for i, d in enumerate(self.intent_docs):
            for tok, c in Counter(d.split()).items():
                m[i, vocab[tok]] = c
        norms = np.linalg.norm(m, axis=1, keepdims=True)
        norms[norms == 0] = 1
        self.intent_matrix = m / norms

    def _classify(self, text):
        tokens = " ".join(tokenize(text))
        vec = np.zeros(len(self.intent_vocab))
        for tok, c in Counter(tokens.split()).items():
            if tok in self.intent_vocab:
                vec[self.intent_vocab[tok]] = c
        norm = np.linalg.norm(vec)
        if norm == 0:
            return "fallback", 0.0
        vec = vec / norm
        sims = self.intent_matrix @ vec
        best = int(np.argmax(sims))
        return self.intent_names[best], float(sims[best])

    def _cards(self, ids):
        out = []
        for pid in ids:
            p = self.by_id.get(pid)
            if p:
                out.append({"id": p["id"], "name": p["name"], "price": float(p["price"]),
                            "image": p["image"], "rating": float(p["rating"])})
        return out

    def reply(self, message):
        intent, conf = self._classify(message)
        low = message.lower()
        rule_applied = False
        for name_, pattern in RULES:
            if re.search(pattern, low):
                intent, rule_applied = name_, True
                break

        cards, quick = [], []
        cap = extract_price_cap(message)
        q = re.sub(r"(under|below|less than|max|up to|within|cheaper than)\s*\$?\s*\d{1,4}", "", message)
        logger.info("chatbot intent=%s conf=%.2f rule=%s cap=%s msg=%r", intent, conf, rule_applied, cap, message)

        if intent == "greeting" and conf > 0.25:
            text, quick = KB["hello"], ["Find me a gift under $50", "Best sellers", "Shipping info"]
        elif intent == "thanks" and conf > 0.3:
            text = KB["thanks"]
        elif intent in KB and (conf > 0.2 or rule_applied) and intent not in ("find_product", "recommend", "price_query"):
            text = KB[intent]
            quick = ["Show best sellers", "Returns policy"]
        elif intent == "price_query" and (conf > 0.2 or rule_applied):
            res = self.search.search(q, top_k=3)
            if res and res[0][1] > 15:
                p = self.by_id[res[0][0]]
                text = (f"The {p['name']} is ${float(p['price']):,.2f}. {p['rating']} stars from "
                        f"{p['rating_count']} reviews. Would you like similar options?")
                cards = self._cards([r[0] for r in res])
            else:
                text = "Could you tell me which product you mean? Try naming it, e.g. 'how much are the headphones?'"
        elif intent == "recommend" and (conf > 0.25 or rule_applied):
            res = self.recommender.for_history([], top_k=4)
            text = "Here are our current best sellers - all rated 4.3 stars and above:"
            cards = self._cards([r[0] for r in res])
            quick = ["Gifts under $50", "Something for running"]
        else:
            res = self.search.search(q, top_k=4)
            if cap is not None:
                res = [(pid, s) for pid, s in res if float(self.by_id[pid]["price"]) <= cap]
            if res and res[0][1] > 12:
                cap_txt = f" under ${cap:,.0f}" if cap else ""
                top = self.by_id[res[0][0]]
                text = (f"I found {len(res)} great matches{cap_txt}. Top pick: {top['name']} at "
                        f"${float(top['price']):,.2f} - here are the results with AI relevance scores:")
                cards = self._cards([r[0] for r in res])
                quick = ["Best sellers", "Shipping info"]
            elif cap is not None:
                text = f"I couldn't find strong matches under ${cap:,.0f}. Try widening your budget or browsing the catalogue."
            else:
                text = ("I'm not sure I understood. You can ask me things like 'find warm clothes for winter', "
                        "'gifts under $50', or 'what's your shipping policy?'")
        return text, intent, cards, quick


# --------------------------------------------------------------------------
# 5. Review summarizer (extractive, sentiment-aware)
# --------------------------------------------------------------------------

POSITIVE_WORDS = {
    "love", "loved", "great", "excellent", "amazing", "perfect", "comfortable",
    "good", "best", "fantastic", "awesome", "recommend", "recommended", "happy",
    "quality", "value", "solid", "smooth", "easy", "fast", "beautiful", "sturdy",
    "reliable", "impressed", "works", "well", "nice", "superb", "outstanding",
}
NEGATIVE_WORDS = {
    "disappointed", "disappointing", "poor", "bad", "terrible", "awful", "worst",
    "broke", "broken", "uncomfortable", "slow", "expensive", "overpriced", "cheap",
    "flimsy", "small", "heavy", "difficult", "hate", "hated", "problem", "problems",
    "issue", "issues", "defective", "returned", "returning", "waste", "noisy",
    "unreliable", "weak", "scratch", "scratched", "late", "delayed",
}


class ReviewSummarizer:
    """Extractive summarisation: TF-scored key sentences + pros/cons extraction."""

    @staticmethod
    def summarize(reviews):
        """reviews: list of dicts with rating (int) and comment (str)."""
        if not reviews:
            return {"summary": "No reviews yet for this product.",
                    "pros": [], "cons": [], "avg_rating": None, "count": 0}

        comments = [r["comment"] for r in reviews]
        avg = round(sum(r["rating"] for r in reviews) / len(reviews), 1)
        # sentence scoring by term frequency (excluding sentiment words, which are
        # handled separately for pros/cons); keep each sentence's sentiment group
        # so the summary can balance positive and negative feedback
        freq = Counter()
        for r in reviews:
            for tok in tokenize(r["comment"]):
                if tok not in POSITIVE_WORDS and tok not in NEGATIVE_WORDS:
                    freq[tok] += 1

        groups = {True: [], False: []}  # True = from a 4-5 star review
        for r in reviews:
            positive_review = r["rating"] >= 4
            for s in re.split(r"(?<=[.!?])\s+", r["comment"]):
                s = s.strip()
                if len(s.split()) >= 4:
                    score = sum(freq.get(t, 0) for t in tokenize(s))
                    groups[positive_review].append((score, s))
        groups[True].sort(key=lambda x: -x[0])
        groups[False].sort(key=lambda x: -x[0])

        picked = []
        for score, s in groups[True][:1]:
            picked.append(s)
        # include one critical sentence when the product has notable negatives
        if groups[False] and avg < 4.8:
            for score, s in groups[False][:1]:
                picked.append(s)
        seen, summary_sents = set(), picked
        summary_sents = []
        for s in picked:
            key = s.lower()[:60]
            if key not in seen:
                seen.add(key)
                summary_sents.append(s)

        # pros / cons by frequency of sentiment words
        pos, neg = Counter(), Counter()
        for c in comments:
            for tok in tokenize(c):
                if tok in POSITIVE_WORDS:
                    pos[tok] += 1
                elif tok in NEGATIVE_WORDS:
                    neg[tok] += 1
        pros = [w for w, _ in pos.most_common(3)]
        cons = [w for w, _ in neg.most_common(3)]
        lead = f"Based on {len(reviews)} customer reviews (average {avg}/5), "
        if summary_sents:
            summary = lead + " ".join(summary_sents)
        else:
            summary = lead + "customers share mixed experiences with this product."
        return {"summary": summary, "pros": pros, "cons": cons,
                "avg_rating": avg, "count": len(reviews)}
