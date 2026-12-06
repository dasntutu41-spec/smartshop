# SmartShop AI - AI-Driven E-Commerce Enhancement

**PDWD-GAS Summative Project** · Full-stack: **Django (DRF) + React (Vite) + MySQL + Docker + Postman**

Five AI features (all run locally, no API keys needed):

| # | Feature | Endpoint | Technique |
|---|---------|----------|-----------|
| 1 | AI Semantic Smart Search | `GET /api/ai/search/?q=...` | TF-IDF + cosine similarity, synonym & budget extraction |
| 2 | Personalized Recommendations | `GET /api/ai/recommend/?viewed=1,5` | Content-based filtering (75% similarity + 25% popularity) |
| 3 | Virtual Shopping Assistant | `POST /api/ai/chat/` | NLP intent classification + rule layer + knowledge base |
| 4 | Dynamic Product Descriptions | `POST /api/ai/describe/` | Template-driven NLG |
| 5 | Customer Review Summarization | `GET /api/ai/reviews/<id>/summarize/` | Extractive TF scoring + pros/cons extraction |

## Quick start in VS Code (2 terminals)

**Terminal 1 - backend (Django API on port 8000):**

```powershell
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data          # first run only
python manage.py runserver          # http://127.0.0.1:8000
```

**Terminal 2 - frontend (React on port 5173):**

```powershell
cd frontend
npm install                         # first run only
npm run dev                         # http://localhost:5173
```

Then open **http://localhost:5173** in your browser.

**MySQL (optional but recommended for the brief):** create the database
`CREATE DATABASE shopsmart_ai;` then set `MYSQL_PASSWORD` (see
`backend/.env.example`) and re-run `python manage.py migrate` + `seed_data`.
Without MySQL credentials the app automatically uses SQLite, so the demo
always works.

**Admin dashboard:** http://localhost:5173/admin - sign in with `admin` / `admin123`.
Django's native admin is also available at http://127.0.0.1:8000/admin/ (same credentials).

## Testing

```powershell
# unit + integration tests (38 tests)
cd backend ; python manage.py test shop

# performance / load test (150 requests, 8 workers)
cd .. ; python load_test.py
```

## Docker deployment

```powershell
docker compose up --build     # starts MySQL + Django API + React frontend
# frontend: http://localhost:5173  ·  API: http://localhost:8000/api/
```

## Postman

Import `postman/ShopSmart_AI.postman_collection.json`, set nothing - the
`baseUrl` variable defaults to `http://127.0.0.1:8000/api`. The collection
has 4 folders: Catalogue, AI Features, Orders, Admin.

## 5-minute demo script (assessor walkthrough)

1. **Home** - present the hero + best sellers loaded live from the Django API.
2. **AI search** - type `warm clothes for winter` in the AI search box; show
   ranked results with AI relevance scores (TF-IDF + cosine similarity).
3. **Budget understanding** - search `gifts under 50`; show the AI extracts
   the price cap.
4. **Product page** - open the Merino Wool Hoodie; show the **AI Review
   Summary** box (pros/cons chips, extractive summarization).
5. **Chatbot** - ask `find me wireless headphones` then
   `what is your shipping policy?`; show intents + product cards.
6. **Recommendations** - add items to cart; show "You may also like"
   (content-based recommender).
7. **Checkout** - place an order end-to-end; show stock updating.
8. **Admin dashboard** - sign in (`admin` / `admin123`); show KPIs, sales
   chart, chatbot intent analytics; generate an **AI product description**.
9. **Evidence** - in VS Code: run `python manage.py test shop` (38 tests),
   then `python load_test.py`; show `postman/` collection and `docker-compose.yml`.

## Project structure

```
smartshop-django/
├── backend/                 # Django + DRF API
│   ├── smartshop/           # project settings (MySQL + SQLite fallback, CORS, logging)
│   ├── shop/                # models, serializers, views, AI engine, tests
│   │   ├── ai/engine.py     # all five AI components
│   │   └── management/commands/seed_data.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/                # React (Vite) SPA
│   ├── src/pages/           # Home, Products, ProductDetail, Cart, Checkout, Orders, Admin
│   ├── src/components/      # Navbar, ProductCard, Chatbot widget
│   └── Dockerfile (+ nginx.conf)
├── postman/                 # Postman collection
├── docker-compose.yml       # MySQL + backend + frontend
├── load_test.py             # performance test
└── capture_screens.py       # evidence screenshot generator
```
