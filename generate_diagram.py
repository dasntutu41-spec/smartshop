"""Draw the SmartShop AI architecture diagram (Django + React + MySQL + Docker)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(12.8, 7.2), dpi=150)
ax.set_xlim(0, 128)
ax.set_ylim(0, 72)
ax.axis("off")
fig.patch.set_facecolor("#f8fafc")

BLUE, DARK, ORANGE, GREEN, PURPLE = "#2563eb", "#0f172a", "#f59e0b", "#16a34a", "#7c3aed"


def box(x, y, w, h, label, sub="", color=BLUE, fs=11.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=2.2",
                                fc="white", ec=color, lw=2.2))
    ax.text(x + w / 2, y + h / 2 + (1.6 if sub else 0), label, ha="center", va="center",
            fontsize=fs, fontweight="bold", color=color)
    if sub:
        ax.text(x + w / 2, y + h / 2 - 2.6, sub, ha="center", va="center",
                fontsize=8.5, color="#64748b", linespacing=1.35)


def arrow(x1, y1, x2, y2, color=DARK, style="-|>", ls="-", label=""):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=style, mutation_scale=16,
                                 lw=1.8, color=color, linestyle=ls))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.6, label, ha="center", fontsize=8,
                color=color, style="italic")


# layers
box(4, 40, 26, 22, "User / Browser", "React SPA (Vite)\nHome · Products · Cart\nCheckout · Orders · Admin", ORANGE)
box(36, 40, 26, 22, "REST API Layer", "Django REST Framework\nJSON over HTTPS\nCSRF + session auth", BLUE)
box(68, 40, 26, 22, "AI Engine (Python)", "TF-IDF semantic search\nContent-based recommender\nNLG · NLP chatbot\nReview summarizer", PURPLE)
box(100, 40, 24, 22, "MySQL Database", "Products · Reviews\nOrders · Chat/Search logs\n(phpMyAdmin client)", GREEN)

# CI/CD + tools row
box(4, 10, 26, 16, "VS Code", "Development IDE\nTwo-terminal run:\nAPI :8000 · Web :5173", DARK)
box(36, 10, 26, 16, "Postman", "API test collection\n12 requests, 4 folders", DARK)
box(68, 10, 26, 16, "pytest / load test", "38 Django tests\n150-request load test", DARK)
box(100, 10, 24, 16, "Docker", "docker-compose:\nMySQL + API + Web", DARK)

arrow(30, 51, 36, 51, label="HTTPS /api/*")
arrow(62, 51, 68, 51, label="in-process")
arrow(94, 51, 100, 51, label="ORM (mysqlclient)")
arrow(17, 26, 17, 40, color="#94a3b8", ls="--")
arrow(49, 26, 49, 40, color="#94a3b8", ls="--")
arrow(81, 26, 81, 40, color="#94a3b8", ls="--")
arrow(112, 26, 112, 40, color="#94a3b8", ls="--")

ax.text(64, 68.5, "SmartShop AI - System Architecture", ha="center",
        fontsize=16, fontweight="bold", color=DARK)
ax.text(64, 65.5, "AI-Driven E-Commerce Enhancement · Django + React + MySQL + Docker",
        ha="center", fontsize=10.5, color="#64748b")
ax.text(64, 3.5, "Five AI features: semantic search · personalized recommendations · virtual shopping assistant · dynamic product descriptions · review summarization",
        ha="center", fontsize=9.5, color=BLUE, fontweight="bold")

plt.savefig(r"C:\Users\DASnT\Dola\chats\2026-12-04\new-chat\screenshots_django\architecture_diagram.png",
            bbox_inches="tight", facecolor="#f8fafc")
print("diagram saved")
