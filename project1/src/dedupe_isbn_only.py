import argparse
from sqlalchemy import create_engine, text


def dedupe_by_isbn_only(engine):
    """Дедупликация ТОЛЬКО по ISBN (без fuzzy matching)"""
    with engine.begin() as conn:
        # Находим дубликаты по ISBN БЕЗ нормализации (может нарушить UNIQUE constraint)
        print("Поиск дубликатов по нормализованному ISBN...")
        
        # Получаем список всех ISBN с их нормализованными версиями
        rows = conn.execute(text(
            """
            SELECT id, isbn, REPLACE(REPLACE(isbn, '-', ''), ' ', '') as normalized_isbn
            FROM products 
            WHERE isbn IS NOT NULL 
            ORDER BY normalized_isbn, id
            """
        )).fetchall()
        
        # Группируем по нормализованному ISBN
        by_isbn = {}
        for rid, original_isbn, normalized_isbn in rows:
            by_isbn.setdefault(normalized_isbn, []).append(rid)
        
        # Объединяем дубликаты
        merged = 0
        for isbn, ids in by_isbn.items():
            if len(ids) <= 1:
                continue
            
            # Оставляем первую запись, остальные удаляем
            keep = ids[0]
            print(f"ISBN {isbn}: объединяю {len(ids)} записей в product_id={keep}")
            
            for dup in ids[1:]:
                # Переносим все offers к основной записи
                conn.execute(text(
                    "UPDATE offers SET product_id=:keep WHERE product_id=:dup"
                ), {'keep': keep, 'dup': dup})
                
                # Переносим все attributes к основной записи
                conn.execute(text(
                    "UPDATE attributes SET product_id=:keep WHERE product_id=:dup"
                ), {'keep': keep, 'dup': dup})
                
                # Удаляем дубликат
                conn.execute(text(
                    "DELETE FROM products WHERE id=:dup"
                ), {'dup': dup})
                
                merged += 1
        
        return merged


def print_stats(engine):
    """Вывести статистику по БД"""
    with engine.begin() as conn:
        products = conn.execute(text("SELECT COUNT(*) FROM products")).scalar()
        offers = conn.execute(text("SELECT COUNT(*) FROM offers")).scalar()
        attributes = conn.execute(text("SELECT COUNT(*) FROM attributes")).scalar()
        with_isbn = conn.execute(text("SELECT COUNT(*) FROM products WHERE isbn IS NOT NULL")).scalar()
        without_isbn = conn.execute(text("SELECT COUNT(*) FROM products WHERE isbn IS NULL")).scalar()
        
        print("\n" + "="*60)
        print("СТАТИСТИКА БАЗЫ ДАННЫХ:")
        print("="*60)
        print(f"Продуктов:       {products}")
        print(f"  - с ISBN:      {with_isbn} ({with_isbn/products*100:.1f}%)")
        print(f"  - без ISBN:    {without_isbn} ({without_isbn/products*100:.1f}%)")
        print(f"Offers:          {offers}")
        print(f"Attributes:      {attributes}")
        print("="*60)


def main():
    parser = argparse.ArgumentParser(description='Дедупликация только по ISBN')
    parser.add_argument('--db', default='sqlite:///encyclopedia.db', help='Строка подключения к БД (по умолчанию SQLite рядом с проектом)')
    args = parser.parse_args()
    
    engine = create_engine(args.db)
    
    print("\n" + "="*60)
    print("ДЕДУПЛИКАЦИЯ ПО ISBN (без fuzzy matching)")
    print("="*60)
    
    print("\nСтатистика ДО дедупликации:")
    print_stats(engine)
    
    merged = dedupe_by_isbn_only(engine)
    
    print(f"\n✅ Объединено дубликатов по ISBN: {merged}")
    
    print("\nСтатистика ПОСЛЕ дедупликации:")
    print_stats(engine)


if __name__ == '__main__':
    main()
