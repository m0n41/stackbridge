# owner_id ссылается на id из таблицы users (seed).

PRODUCTS = [
    {"id": 1, "name": "Ноутбук", "price": 90000, "owner_id": 2},
    {"id": 2, "name": "Мышь", "price": 2500, "owner_id": 2},
    {"id": 3, "name": "Клавиатура", "price": 5500, "owner_id": 1},
]

SHOPS = [
    {"id": 1, "name": "Магазин на Ленина", "owner_id": 2},
    {"id": 2, "name": "Магазин на Гагарина", "owner_id": 1},
]

ORDERS = [
    {"id": 1, "product_id": 1, "quantity": 1, "owner_id": 3},
    {"id": 2, "product_id": 2, "quantity": 5, "owner_id": 3},
    {"id": 3, "product_id": 1, "quantity": 2, "owner_id": 4},
    {"id": 4, "product_id": 3, "quantity": 1, "owner_id": 4},
]
