"""
Простой скрипт для запуска Selenium-парсера
"""
import argparse
from pathlib import Path
from src.parsers.selenium_parser import SeleniumBookParser
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(description='Парсинг через Selenium')
    # Удобный одиночный флаг
    parser.add_argument('--store', choices=['labirint', 'chitai-gorod', 'book24', 'ozon', 'all'],
                       help='Какой магазин парсить (короткий вариант)')
    # Обратная совместимость: несколько магазинов
    parser.add_argument('--stores', nargs='+',
                       choices=['labirint', 'chitai-gorod', 'book24', 'ozon', 'all'],
                       default=['all'],
                       help='Какие магазины парсить (можно несколько)')
    parser.add_argument('--pages', type=int, default=3,
                       help='Сколько страниц (для Book24/Лабиринт/Читай-город)')
    parser.add_argument('--max-books', type=int, default=0,
                       help='Сколько книг собрать для Ozon (если 0 — считать как pages*100)')
    parser.add_argument('--headless', action='store_true',
                       help='Запустить браузер в фоновом режиме (без окна)')
    
    args = parser.parse_args()
    
    headless = args.headless
    
    # Приоритет у --store, затем --stores
    stores = [args.store] if args.store else args.stores
    if 'all' in stores:
        stores = ['labirint', 'chitai-gorod', 'book24', 'ozon']
    
    logger.info("="*70)
    logger.info(f"Режим: {'Фоновый (headless)' if headless else 'С отображением браузера'}")
    logger.info(f"Магазины: {', '.join(stores)}")
    logger.info(f"Страниц (для page-based): {args.pages}")
    if 'ozon' in stores:
        logger.info(f"Ozon max-books: {args.max_books if args.max_books else args.pages*100}")
    logger.info("="*70)
    
    selenium_parser = SeleniumBookParser(headless=headless)
    data_dir = Path(__file__).parent / "data" / "raw"
    data_dir.mkdir(parents=True, exist_ok=True)
    results = {}
    
    try:
        if 'labirint' in stores:
            logger.info("\n" + "="*70)
            logger.info("📚 ЛАБИРИНТ")
            logger.info("="*70)
            books = selenium_parser.parse_labirint(max_pages=args.pages)
            selenium_parser._save_progress(books, str(data_dir / 'labirint.jsonl'))
            results['labirint'] = len(books)
            logger.info(f"✓ Лабиринт: собрано {len(books)} книг\n")
        
        if 'chitai-gorod' in stores:
            logger.info("\n" + "="*70)
            logger.info("📚 ЧИТАЙ-ГОРОД")
            logger.info("="*70)
            books = selenium_parser.parse_chitai_gorod(max_pages=args.pages)
            selenium_parser._save_progress(books, str(data_dir / 'chitai_gorod.jsonl'))
            results['chitai-gorod'] = len(books)
            logger.info(f"✓ Читай-город: собрано {len(books)} книг\n")
        
        if 'book24' in stores:
            logger.info("\n" + "="*70)
            logger.info("📚 BOOK24")
            logger.info("="*70)
            books = selenium_parser.parse_book24(max_pages=args.pages)
            selenium_parser._save_progress(books, str(data_dir / 'book24.jsonl'))
            results['book24'] = len(books)
            logger.info(f"✓ Book24: собрано {len(books)} книг\n")
        
        if 'ozon' in stores:
            logger.info("\n" + "="*70)
            logger.info("📚 OZON")
            logger.info("="*70)
            target = args.max_books if args.max_books and args.max_books > 0 else args.pages * 100
            books = selenium_parser.parse_ozon(max_books=target)
            selenium_parser._save_progress(books, str(data_dir / 'ozon_books.jsonl'))
            results['ozon'] = len(books)
            logger.info(f"✓ Ozon: собрано {len(books)} книг\n")
        
        # Итоги
        logger.info("\n" + "="*70)
        logger.info("📊 ИТОГОВАЯ СТАТИСТИКА")
        logger.info("="*70)
        total = 0
        for store, count in results.items():
            logger.info(f"{store:20} : {count:6} книг")
            total += count
        logger.info("-"*70)
        logger.info(f"{'ВСЕГО':20} : {total:6} книг")
        logger.info("="*70)
        
        print(f"\n✅ Парсинг завершен! Собрано {total} книг")
        print(f"📁 Файлы в: {data_dir}")
        
    finally:
        selenium_parser.close()
        logger.info("\n🔒 Браузер закрыт")


if __name__ == '__main__':
    main()
