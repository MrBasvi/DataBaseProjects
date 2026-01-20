import json
import argparse
import os
from typing import Iterable
from sqlalchemy import create_engine, text


def iter_jsonl(path: str) -> Iterable[dict]:
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            yield json.loads(line)


def ensure_schema(engine):
    """Создает схему БД SQLite."""
    schema_sql = """
    PRAGMA foreign_keys = ON;
    CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        canonical_name TEXT NOT NULL,
        description TEXT,
        isbn TEXT UNIQUE,
        authors TEXT,
        publisher TEXT,
        year INT,
        genre TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS offers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INT REFERENCES products(id) ON DELETE CASCADE,
        website_name TEXT NOT NULL,
        url TEXT NOT NULL,
        price REAL,
        date_parsed TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    CREATE TABLE IF NOT EXISTS attributes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        product_id INT REFERENCES products(id) ON DELETE CASCADE,
        attribute_name TEXT NOT NULL,
        attribute_value TEXT
    );

    CREATE INDEX IF NOT EXISTS idx_products_isbn ON products(isbn);
    CREATE INDEX IF NOT EXISTS idx_products_name ON products(canonical_name);
    CREATE INDEX IF NOT EXISTS idx_offers_product ON offers(product_id);
    """
    with engine.begin() as conn:
        conn.connection.executescript(schema_sql)


def upsert_product(conn, item: dict) -> int:
    isbn = (item.get('isbn') or '').replace('-', '').strip() or None
    authors = ', '.join(item.get('authors', [])) if isinstance(item.get('authors'), list) else item.get('authors')
    canonical_name = item.get('title') or ''
    
    # Валидация года
    year = item.get('year')
    if year:
        try:
            year = int(str(year)[:4])  # Берем первые 4 цифры
        except (ValueError, TypeError):
            year = None
    
    # Если есть ISBN, используем ON CONFLICT для обновления
    if isbn:
        res = conn.execute(text(
            """
            INSERT INTO products (canonical_name, description, isbn, authors, publisher, year, genre)
            VALUES (:canonical_name, :description, :isbn, :authors, :publisher, :year, :genre)
            ON CONFLICT (isbn) DO UPDATE SET
                canonical_name = EXCLUDED.canonical_name,
                description = EXCLUDED.description,
                authors = EXCLUDED.authors,
                publisher = EXCLUDED.publisher,
                year = EXCLUDED.year,
                genre = EXCLUDED.genre
            RETURNING id
            """
        ), {
            'canonical_name': canonical_name,
            'description': item.get('description'),
            'isbn': isbn,
            'authors': authors,
            'publisher': item.get('publisher'),
            'year': year,
            'genre': item.get('genre'),
        })
    else:
        # Без ISBN - просто вставляем как новую запись
        res = conn.execute(text(
            """
            INSERT INTO products (canonical_name, description, isbn, authors, publisher, year, genre)
            VALUES (:canonical_name, :description, NULL, :authors, :publisher, :year, :genre)
            RETURNING id
            """
        ), {
            'canonical_name': canonical_name,
            'description': item.get('description'),
            'authors': authors,
            'publisher': item.get('publisher'),
            'year': year,
            'genre': item.get('genre'),
        })
    
    row = res.first()
    return row[0]


def insert_offer(conn, product_id: int, item: dict):
    # Используем website/source из JSON, но записываем в 'website_name' в БД
    website = item.get('website') or item.get('website_name') or item.get('source')
    if not website:
        print(f"Warning: skipping offer for product {product_id} - no website specified")
        return
    
    # Извлекаем цену
    price = item.get('price')
    if price:
        try:
            price = float(price)
        except (ValueError, TypeError):
            price = None
    
    conn.execute(text(
        """
        INSERT INTO offers (product_id, website_name, url, price)
        VALUES (:product_id, :website_name, :url, :price)
        """
    ), {
        'product_id': product_id,
        'website_name': website,
        'url': item.get('url'),
        'price': price,
    })


def insert_attributes(conn, product_id: int, item: dict):
    """Вставка дополнительных атрибутов продукта. Пропускает дубликаты."""
    # Собираем атрибуты из разных полей JSON
    attrs_to_insert = {}
    
    # Берем из явного поля attributes если есть
    if 'attributes' in item and isinstance(item['attributes'], dict):
        attrs_to_insert.update(item['attributes'])
    
    # Добавляем другие полезные поля как атрибуты (price теперь в offers)
    field_mapping = {
        'pages': 'Страниц',
        'format': 'Формат',
        'binding': 'Переплет',
        'age_restrictions': 'Возраст',
        'series': 'Серия',
    }
    
    for json_field, attr_name in field_mapping.items():
        if json_field in item and item[json_field]:
            attrs_to_insert[attr_name] = item[json_field]
    
    # Вставляем все собранные атрибуты, пропуская дубликаты
    for attr_name, attr_value in attrs_to_insert.items():
        if attr_value is None:
            continue
        
        # Проверяем, существует ли уже такой атрибут для этого продукта
        existing = conn.execute(text(
            """
            SELECT id FROM attributes 
            WHERE product_id = :product_id AND attribute_name = :attribute_name
            """
        ), {
            'product_id': product_id,
            'attribute_name': attr_name,
        }).first()
        
        # Если атрибута не существует, вставляем его
        if not existing:
            conn.execute(text(
                """
                INSERT INTO attributes (product_id, attribute_name, attribute_value)
                VALUES (:product_id, :attribute_name, :attribute_value)
                """
            ), {
                'product_id': product_id,
                'attribute_name': attr_name,
                'attribute_value': str(attr_value),
            })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', required=True, help='SQLAlchemy DB URL')
    parser.add_argument('--inputs', nargs='+', default=[
        'data/raw/labirint.jsonl',
        'data/raw/chitai_gorod.jsonl',
        'data/raw/book24.jsonl',
        'data/raw/ozon_books.jsonl',
    ])
    args = parser.parse_args()

    engine = create_engine(args.db)
    ensure_schema(engine)

    with engine.begin() as conn:
        count = 0
        for path in args.inputs:
            if not os.path.exists(path):
                print(f"Skipping {path} - file not found")
                continue
            print(f"Loading {path}...")
            for item in iter_jsonl(path):
                pid = upsert_product(conn, item)
                insert_offer(conn, pid, item)
                insert_attributes(conn, pid, item)
                count += 1
                if count % 100 == 0:
                    print(f"  Loaded {count} items...")
        print(f"\nTotal loaded: {count} items")


if __name__ == '__main__':
    main()
