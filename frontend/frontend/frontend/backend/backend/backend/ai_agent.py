
from backend.database import get_products


def shopping_assistant(message):
    products = get_products()
    text = message.lower()

    # تشخیص درخواست بودجه
    digits = "".join(
        char for char in text if char.isdigit()
    )

    budget = int(digits) * 1000000 if digits else None

    # تشخیص محصولات مرتبط
    keywords = {
        "هدفون": ["هدفون", "headphone", "هندزفری"],
        "ساعت": ["ساعت", "watch"],
        "کیبورد": ["کیبورد", "keyboard"],
        "اسپیکر": ["اسپیکر", "speaker"]
    }

    matched = []

    for product in products:
        name = product["name"].lower()

        for words in keywords.values():
            if any(word in text for word in words):
                if any(word in name for word in words):
                    matched.append(product)
                    break

    if not matched:
        matched = products

    if budget:
        affordable = [
            p for p in matched
            if p["price"] <= budget and p["stock"] > 0
        ]

        if affordable:
            matched = affordable

    if not matched:
        return {
            "reply": "متأسفم، محصول مناسبی پیدا نکردم.",
            "products": []
        }

    available = [
        p for p in matched if p["stock"] > 0
    ]

    if not available:
        return {
            "reply": "این محصولات فعلاً موجود نیستند.",
            "products": matched
        }

    selected = available[:3]

    names = "، ".join(p["name"] for p in selected)

    reply = (
        f"بر اساس درخواستت، این محصولات را پیشنهاد می‌کنم: "
        f"{names}. می‌توانی آن‌ها را به سبد خرید اضافه کنی."
    )

    return {
        "reply": reply,
        "products": selected
    }
