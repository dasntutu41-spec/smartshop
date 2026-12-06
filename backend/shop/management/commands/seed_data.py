"""Seed the SmartShop AI database with the demo catalogue and reviews.

Usage:  python manage.py seed_data
"""
import random
from decimal import Decimal

from django.core.management.base import BaseCommand
from shop.models import Product, Review

PRODUCTS = [
    ("Wireless Noise-Cancelling Headphones", "Electronics", 199.99, 34,
     "Over-ear wireless headphones with active noise cancellation, 40-hour battery life, "
     "Bluetooth 5.3 multipoint pairing and a foldable travel case. Perfect for commuting, "
     "open-plan offices and long flights.",
     "wireless,noise cancelling,bluetooth,commute,music", "p01_headphones.jpg", 4.7, 128, 214),
    ("Smart Fitness Watch Pro", "Electronics", 149.50, 52,
     "AMOLED smartwatch with continuous heart-rate and SpO2 tracking, built-in GPS, 100+ "
     "sport modes, sleep analysis and 14-day battery life. Compatible with iOS and Android.",
     "smartwatch,fitness,gps,health,running", "p02_watch.jpg", 4.5, 96, 187),
    ("Portable Bluetooth Speaker", "Electronics", 79.99, 61,
     "Rugged IPX7 waterproof Bluetooth speaker with 360-degree sound, 20-hour playtime and "
     "stereo pairing. Ideal for pool parties, picnics and the beach.",
     "speaker,bluetooth,waterproof,outdoor,music", "p03_speaker.jpg", 4.6, 84, 163),
    ("4K Action Camera", "Electronics", 249.00, 18,
     "Compact action camera with 4K60 video, electronic image stabilisation, waterproof to "
     "10 m without a case and a 2-inch touch screen. Includes mounting kit.",
     "camera,4k,action,waterproof,vlogging", "p04_camera.jpg", 4.4, 57, 98),
    ("Ultra Boost Running Shoes", "Fitness", 129.95, 40,
     "Lightweight running shoes with responsive foam cushioning, breathable knit upper and "
     "energy-return midsole. Great for daily runs, marathons and treadmill training.",
     "shoes,running,training,comfortable,marathon", "p05_sneakers.jpg", 4.8, 142, 231),
    ("Anti-Theft Travel Backpack", "Fashion", 89.00, 47,
     "Water-resistant 25 L backpack with hidden zippers, padded 15.6-inch laptop sleeve, "
     "USB charging port and luggage strap. Designed for commuters and travellers.",
     "backpack,travel,laptop,anti-theft,commute", "p06_backpack.jpg", 4.6, 73, 156),
    ("Polarized Sunglasses", "Fashion", 59.99, 75,
     "Lightweight polarized sunglasses with UV400 protection, scratch-resistant lenses and a "
     "unisex frame. Comes with a hard case and cleaning cloth.",
     "sunglasses,uv protection,summer,driving,fashion", "p07_sunglasses.jpg", 4.3, 64, 142),
    ("Premium Merino Wool Hoodie", "Fashion", 109.00, 29,
     "Soft merino wool-blend hoodie that regulates temperature naturally. Odour-resistant, "
     "machine washable and warm without bulk - a great winter layer.",
     "hoodie,wool,warm,winter,comfortable", "p08_hoodie.jpg", 4.7, 51, 119),
    ("Handmade Ceramic Mug Set", "Home", 34.99, 88,
     "Set of four 350 ml stoneware mugs, glazed and fired by hand. Microwave and dishwasher "
     "safe with a comfortable handle - a lovely gift for coffee and tea drinkers.",
     "mugs,ceramic,coffee,tea,gift", "p09_mugs.jpg", 4.9, 167, 205),
    ("Smart Ambient LED Desk Lamp", "Home", 64.50, 43,
     "Smart LED desk lamp with 16 million colours, app and voice control (Alexa/Google), "
     "scheduled scenes and a USB charging port in the base.",
     "lamp,led,smart home,voice control,desk", "p10_lamp.jpg", 4.5, 69, 134),
    ("Eco-Friendly Cork Yoga Mat", "Fitness", 49.99, 58,
     "Natural cork yoga mat with a non-slip rubber base, alignment lines and a carry strap. "
     "Antimicrobial surface, 5 mm cushioning - perfect for hot yoga and home practice.",
     "yoga mat,cork,fitness,non-slip,home practice", "p11_yogamat.jpg", 4.6, 88, 173),
    ("Insulated Stainless Water Bottle 1L", "Fitness", 29.99, 97,
     "Double-wall vacuum insulated bottle that keeps drinks cold for 24 h or hot for 12 h. "
     "Leak-proof lid, BPA-free stainless steel, fits standard cup holders.",
     "bottle,water,insulated,hydration,travel", "p12_bottle.jpg", 4.7, 193, 268),
]

REVIEW_TEMPLATES = [
    (5, "Absolutely love it! The quality is excellent and it arrived two days earlier than "
        "expected. Would definitely recommend to anyone."),
    (5, "Best purchase I've made this year. Works perfectly and the build quality feels "
        "premium. Great value for the price."),
    (4, "Really good overall. Very comfortable and does exactly what it promises. Only minor "
        "issue is that the packaging could be better."),
    (5, "Great product, fast shipping and fantastic customer service. I use it every single "
        "day and couldn't be happier."),
    (3, "It's okay but I was a bit disappointed. Feels slightly overpriced for what you get, "
        "though the quality itself is fine."),
    (4, "Very happy with this. Solid and reliable. Took off one star because delivery was "
        "delayed by a week."),
    (2, "Unfortunately it broke after three weeks of light use. Disappointed with the "
        "durability - contacted support about a refund."),
    (5, "Perfect gift! My sister loves it. Beautiful design, smooth finish and excellent "
        "quality. Ordering another one for myself."),
    (4, "Good value and comfortable to use daily. Recommend it if you're on a budget."),
    (1, "Terrible experience - the item arrived damaged and scratched. Returning it for a "
        "refund. Waste of money."),
    (5, "Exceeded my expectations. Impressed with how sturdy and well-made it is. Easy to "
        "use straight out of the box."),
    (4, "Happy with the purchase overall. Great performance and reliable. Would buy from "
        "this shop again."),
]

NAMES = ["Sarah L.", "Mark T.", "Jia Wei", "Priya K.", "Ahmed R.", "Emily C.",
         "Daniel W.", "Xiao Mei", "Tom H.", "Nurul A.", "Chris P.", "Linda S."] * 3


class Command(BaseCommand):
    help = "Seed the database with demo catalogue data"

    def handle(self, *args, **options):
        if Product.objects.exists():
            self.stdout.write(self.style.WARNING("Database already seeded - skipping."))
            return
        rng = random.Random(42)
        names = NAMES[:]
        rng.shuffle(names)
        idx = 0
        for (name, category, price, stock, description, tags, image,
             rating, rating_count, sales) in PRODUCTS:
            p = Product.objects.create(
                name=name, category=category, price=Decimal(str(price)),
                stock=stock, description=description, tags=tags, image=image,
                rating=Decimal(str(rating)), rating_count=rating_count, sales=sales,
            )
            n_reviews = rng.randint(6, 10)
            for _ in range(n_reviews):
                r_rating, comment = REVIEW_TEMPLATES[idx % len(REVIEW_TEMPLATES)]
                Review.objects.create(product=p, customer_name=names[idx % len(names)],
                                      rating=r_rating, comment=comment)
                idx += 1
            self.stdout.write(f"  + {name} ({n_reviews} reviews)")
        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(PRODUCTS)} products and {idx} reviews."))
