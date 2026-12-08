"""Seed marketplace products and deterministic catalogue generator."""
import random

products = [
    {"id": "P101", "title": "HP Pavilion", "description": "Everyday laptop for study and office work", "category": "Laptop", "price": 55000, "stock": 5, "version": 1},
    {"id": "P102", "title": "Dell Inspiron", "description": "Productivity laptop with a large display", "category": "Laptop", "price": 62000, "stock": 3, "version": 1},
    {"id": "P103", "title": "Lenovo IdeaPad", "description": "Affordable laptop for students", "category": "Laptop", "price": 48000, "stock": 0, "version": 1},
    {"id": "P104", "title": "Samsung Galaxy", "description": "Android smartphone with modern camera", "category": "Mobile", "price": 30000, "stock": 8, "version": 1},
    {"id": "P105", "title": "ASUS VivoBook", "description": "Lightweight laptop for everyday computing", "category": "Laptop", "price": 58000, "stock": 4, "version": 1},
    {"id": "P106", "title": "Acer Aspire", "description": "Budget laptop for home and office", "category": "Laptop", "price": 45000, "stock": 2, "version": 1},
    {"id": "P107", "title": "iPhone 16", "description": "Premium smartphone with advanced camera", "category": "Mobile", "price": 75000, "stock": 6, "version": 1},
    {"id": "P108", "title": "Lenovo ThinkPad", "description": "Business laptop for programming and work", "category": "Laptop", "price": 59000, "stock": 0, "version": 1},
    {"id": "P109", "title": "HP Mouse", "description": "Wireless computer mouse accessory", "category": "Accessories", "price": 800, "stock": 10, "version": 1},
    {"id": "P110", "title": "MSI Gaming", "description": "High performance gaming laptop", "category": "Laptop", "price": 85000, "stock": 2, "version": 1},
]


def generate_catalogue(size=1000, seed=42):
    """Generate repeatable synthetic records with the required project schema."""
    if size <= len(products):
        return [dict(p) for p in products[:size]]
    rng = random.Random(seed)
    titles = ["HP Pavilion", "Dell Inspiron", "Lenovo IdeaPad", "ASUS VivoBook",
              "Acer Aspire", "Lenovo ThinkPad", "MSI Gaming", "Samsung Galaxy",
              "iPhone 16", "HP Mouse", "Logitech Keyboard", "Wireless Headset"]
    categories = {"HP Mouse": "Accessories", "Logitech Keyboard": "Accessories",
                  "Wireless Headset": "Accessories", "Samsung Galaxy": "Mobile",
                  "iPhone 16": "Mobile"}
    descriptions = ["lightweight laptop for programming", "everyday productivity device",
                    "mobile device with advanced camera", "wireless computer accessory",
                    "portable device for study and office work"]
    generated = [dict(p) for p in products]
    for i in range(len(generated), size):
        title = titles[i % len(titles)]
        category = categories.get(title, "Laptop")
        price = rng.randrange(500, 100001, 100)
        generated.append({
            "id": f"P{i + 1:05d}",
            "title": f"{title} {i + 1}",
            "description": descriptions[i % len(descriptions)],
            "category": category,
            "price": price,
            "stock": rng.randint(0, 20),
            "version": 1,
        })
    return generated


# Twenty-record fixture used for hand tracing in CO1 Session 1.
hand_trace_products = generate_catalogue(20)
