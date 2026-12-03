"""Генерация 100 товаров и обучение Bag-of-Words модели."""
import json
from pathlib import Path

MODEL_VERSION = "ecommerce-bow-v1"
OUTPUT = Path(__file__).resolve().parent.parent / "models" / "ecommerce_model.json"

KEYWORDS = [
    "electronics", "phone", "wireless", "gadget",
    "computer", "work", "audio", "accessory",
    "protection", "case", "power", "charger",
    "mouse", "keyboard", "gaming", "entertainment",
    "home", "speaker", "powerbank", "budget"
]

# Каждый товар имеет уникальные теги, но с нужными пересечениями
TAG_PROFILES = {
    "smartphone": ["electronics", "phone", "wireless", "gadget"],
    "laptop":     ["electronics", "computer", "work", "gadget"],
    "headphones": ["electronics", "audio", "wireless", "gadget"],
    "case":       ["accessory", "phone", "protection"],
    "charger":    ["accessory", "power", "phone"],
    "mouse":      ["accessory", "computer", "wireless"],
    "keyboard":   ["accessory", "computer", "work"],
    "console":    ["electronics", "gaming", "entertainment"],
    "speaker":    ["electronics", "audio", "entertainment"],
    "powerbank":  ["accessory", "power", "wireless"]
}

def generate_dataset(num_items: int = 100) -> dict[str, list[str]]:
    dataset = {}
    categories = list(TAG_PROFILES.keys())

    for i in range(num_items):
        # Берем категории по кругу (0, 1, 2, ..., 9, 0, 1, ...)
        category = categories[i % len(categories)]
        tags = list(TAG_PROFILES[category])

        # Теперь ID всегда предсказуем: PROD_001_SMARTPHONE, PROD_002_LAPTOP и т.д.
        item_id = f"PROD_{i+1:03d}_{category.upper()}"
        dataset[item_id] = tags
    return dataset

def main() -> None:
    dataset = generate_dataset(100)
    vectors = {}

    for item_id, tags_list in dataset.items():
        vector = [1 if kw in tags_list else 0 for kw in KEYWORDS]
        vectors[item_id] = vector

    # Берем первые 10 товаров как "популярные" для fallback
    popular_ids = list(dataset.keys())[:10]

    payload = {
        "version": MODEL_VERSION,
        "keywords": KEYWORDS,
        "vectors": vectors,
        "popular": [{"item_id": tid, "score": 1.0} for tid in popular_ids]
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Model saved: {OUTPUT} (version {MODEL_VERSION}, {len(vectors)} items)")

if __name__ == "__main__":
    main()
