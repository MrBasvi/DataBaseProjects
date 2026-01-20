from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import random
import json
import logging
from typing import List, Dict, Optional
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SeleniumBookParser:
    def __init__(self, headless: bool = True):
        """
        headless=True - браузер работает в фоне (быстрее)
        headless=False - видно окно браузера (для отладки)
        """
        self.headless = headless
        self.driver = None
        self._init_driver()
    
    def _init_driver(self):
        """Инициализация Chrome WebDriver"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument('--headless=new')
        
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_argument('--disable-notifications')
        chrome_options.add_argument('--disable-features=OptimizationGuide,CloudImport,MediaRouter')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        # Отключаем уведомления о том, что это автоматизация
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Скрываем webdriver
        self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        logger.info("✓ Chrome WebDriver инициализирован")
    
    def close(self):
        if self.driver:
            self.driver.quit()
    
    def random_sleep(self, min_sec=2, max_sec=4):
        time.sleep(random.uniform(min_sec, max_sec))
    
    # ========== ЛАБИРИНТ ==========
    def parse_labirint(self, max_pages: int = 10) -> List[Dict]:
        books = []
        base_url = "https://www.labirint.ru/books/"
        
        for page in range(1, max_pages + 1):
            logger.info(f"Лабиринт: страница {page}/{max_pages}")
            
            try:
                url = f"{base_url}?page={page}"
                self.driver.get(url)
                self.random_sleep(2, 4)
                
                # Ждем загрузки карточек книг
                try:
                    WebDriverWait(self.driver, 10).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "div.products-row"))
                    )
                except:
                    logger.warning(f"Не дождались загрузки страницы {page}")
                    continue
                
                # Получаем ссылки на книги
                book_links = self.driver.find_elements(By.CSS_SELECTOR, "a.product-title-link")
                urls = [link.get_attribute('href') for link in book_links if link.get_attribute('href')]
                
                logger.info(f"  Найдено {len(urls)} книг")
                
                for i, book_url in enumerate(urls, 1):
                    try:
                        logger.info(f"    Книга {i}/{len(urls)}")
                        book = self._parse_labirint_book(book_url)
                        if book:
                            books.append(book)
                            
                            # Сохраняем каждые 10 книг
                            if len(books) % 10 == 0:
                                self._save_progress(books, 'data/raw/labirint.jsonl')
                    except Exception as e:
                        logger.error(f"Ошибка при парсинге книги: {e}")
                        continue
                
            except Exception as e:
                logger.error(f"Ошибка на странице {page}: {e}")
                continue
        
        return books
    
    def _parse_labirint_book(self, url: str) -> Optional[Dict]:
        """Парсим одну книгу на Лабиринте"""
        try:
            self.driver.get(url)
            self.random_sleep(1.5, 3)
            
            book = {'url': url, 'source': 'labirint'}
            
            # Название (обязательное поле)
            try:
                title = self.driver.find_element(By.CSS_SELECTOR, 'h1')
                book['title'] = title.text.strip()
            except:
                return None
            
            # Цена
            try:
                price = self.driver.find_element(By.CSS_SELECTOR, 'div.rubl')
                price_text = price.text.replace(' ', '').replace('₽', '')
                book['price'] = float(price_text)
            except:
                pass
            
            # Описание
            try:
                desc = self.driver.find_element(By.CSS_SELECTOR, 'div._content_eijg8_12')
                book['description'] = desc.text.strip()
            except:
                pass
            
            # Характеристики
            try:
                features = self.driver.find_elements(By.CSS_SELECTOR, 'div._feature_mmfyx_1')
                for feature in features:
                    try:
                        name_elem = feature.find_element(By.CSS_SELECTOR, 'div._name_mmfyx_9')
                        label = name_elem.text.strip()
                        
                        # Получаем значение - это следующий div после name
                        value_elem = feature.find_element(By.CSS_SELECTOR, 'div:nth-child(2)')
                        value = value_elem.text.strip()
                        
                        if not value or value == '-':
                            continue
                        
                        # Автор
                        if 'Автор' in label:
                            book['authors'] = value
                        # Издательство
                        elif 'Издательство' in label:
                            book['publisher'] = value
                        # Серия
                        elif 'Серия' in label:
                            book['series'] = value
                        # Жанр
                        elif 'Жанр' in label:
                            book['genre'] = value
                        # ISBN
                        elif 'ISBN' in label:
                            book['isbn'] = value
                        # Язык
                        elif 'Язык' in label:
                            book['language'] = value
                        # Страниц
                        elif 'Страниц' in label:
                            try:
                                pages = int(''.join(filter(str.isdigit, value)))
                                if pages > 0:
                                    book['pages'] = pages
                            except:
                                pass
                        # Размеры/Формат
                        elif 'Размеры' in label:
                            book['format'] = value
                        # Тип обложки/Переплет
                        elif 'Тип обложки' in label:
                            book['binding'] = value
                        # Уровень (для учебных материалов)
                        elif 'Уровень' in label:
                            book['level'] = value
                    except:
                        continue
            except:
                pass
            
            return book
            
        except Exception as e:
            logger.error(f"Ошибка парсинга Лабиринта: {e}")
            return None
    
    # ========== ЧИТАЙ-ГОРОД ==========
    def parse_chitai_gorod(self, max_pages: int = 10) -> List[Dict]:
        books = []
        
        for page in range(1, max_pages + 1):
            logger.info(f"Читай-город: страница {page}/{max_pages}")
            
            try:
                url = f"https://www.chitai-gorod.ru/catalog/books?page={page}"
                self.driver.get(url)
                self.random_sleep(3, 5)
                
                # Прокрутка вниз для подгрузки контента
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                # Ссылки на книги
                book_links = self.driver.find_elements(By.CSS_SELECTOR, 'a.product-card__link, a[href*="/product/"]')
                urls = list(set([link.get_attribute('href') for link in book_links if link.get_attribute('href') and '/product/' in link.get_attribute('href')]))
                
                logger.info(f"  Найдено {len(urls)} книг")
                
                for i, book_url in enumerate(urls, 1):
                    try:
                        logger.info(f"    Книга {i}/{len(urls)}")
                        book = self._parse_chitai_gorod_book(book_url)
                        if book:
                            books.append(book)
                            if len(books) % 10 == 0:
                                self._save_progress(books, 'data/raw/chitai_gorod.jsonl')
                    except:
                        continue
            except Exception as e:
                logger.error(f"Ошибка: {e}")
                continue
        
        return books
    
    def _parse_chitai_gorod_book(self, url: str) -> Optional[Dict]:
        """Парсим одну книгу на Читай-городе"""
        try:
            self.driver.get(url)
            self.random_sleep(2, 3)
            
            book = {'url': url, 'source': 'chitai-gorod'}
            
            # Название
            try:
                title_elem = self.driver.find_element(By.CSS_SELECTOR, 'h1.product-detail-page__title')
                # Получаем только текст заголовка без вложенного div с возрастом
                title_text = self.driver.execute_script("""
                    var h1 = arguments[0];
                    return Array.from(h1.childNodes)
                        .filter(node => node.nodeType === Node.TEXT_NODE)
                        .map(node => node.textContent)
                        .join('').trim();
                """, title_elem)
                if title_text:
                    book['title'] = title_text
                else:
                    return None
            except:
                return None
            
            # Автор
            try:
                author = self.driver.find_element(By.CSS_SELECTOR, 'a[href*="/author/"]')
                book['authors'] = author.text.strip()
            except:
                pass
            
            # Описание
            try:
                desc = self.driver.find_element(By.CSS_SELECTOR, 'article.product-detail-page__detail-text')
                book['description'] = desc.text.strip()
            except:
                pass
            
            # Цена
            try:
                price = self.driver.find_element(By.CSS_SELECTOR, 'span.product-offer-price__actual')
                price_text = price.text.replace('₽', '').replace(' ', '').replace('\xa0', '').strip()
                if price_text:
                    book['price'] = float(price_text)
            except:
                pass
            
            # Характеристики - используем правильную структуру product-properties-item
            try:
                props = self.driver.find_elements(By.CSS_SELECTOR, 'li.product-properties-item')
                for prop in props:
                    try:
                        title_elem = prop.find_element(By.CSS_SELECTOR, 'span.product-properties-item__title')
                        content_elem = prop.find_element(By.CSS_SELECTOR, 'span.product-properties-item__content')
                        
                        label = title_elem.text.strip()
                        value = content_elem.text.strip()
                        
                        if not value or value == '-':
                            continue
                        
                        # Издательство
                        if 'Издательство' in label:
                            book['publisher'] = value
                        # Серия
                        elif 'Серия' in label:
                            book['series'] = value
                        # Возрастные ограничения
                        elif 'Возрастные ограничения' in label or 'Возраст' in label:
                            book['age_restrictions'] = value
                        # Год издания
                        elif 'Год издания' in label or 'Год' in label:
                            try:
                                year = int(value)
                                if year > 1000:
                                    book['year'] = year
                            except:
                                pass
                        # ISBN
                        elif 'ISBN' in label:
                            book['isbn'] = value
                        # Количество страниц
                        elif 'Количество страниц' in label or 'страниц' in label.lower():
                            try:
                                pages = int(value)
                                if pages > 0:
                                    book['pages'] = pages
                            except:
                                pass
                        # Размер/Формат
                        elif 'Размер' in label:
                            book['format'] = value
                        # Язык
                        elif 'Язык' in label:
                            book['language'] = value
                        # Тип обложки/Переплет
                        elif 'Тип обложки' in label or 'Переплет' in label or 'обложк' in label.lower():
                            book['binding'] = value
                        # Тематика (как жанр)
                        elif 'Тематика' in label:
                            book['genre'] = value
                    except:
                        continue
            except:
                pass
            
            return book
        except Exception as e:
            logger.error(f"Ошибка парсинга Читай-города: {e}")
            return None
    
    # ========== BOOK24 ==========
    def parse_book24(self, max_pages: int = 10) -> List[Dict]:
        """Парсим Book24 с многократной прокруткой на каждой странице, чтобы не пропускать карточки."""
        books: List[Dict] = []
        seen_urls: set[str] = set()
        
        for page in range(1, max_pages + 1):
            logger.info(f"Book24: страница {page}/{max_pages}")
            try:
                url = f"https://book24.ru/catalog/page-{page}"
                self.driver.get(url)
                self.random_sleep(3, 5)

                # Прокручиваем страницу несколько раз, пока появляются новые карточки
                prev_count = 0
                no_new = 0
                for scroll_try in range(12):
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(2)
                    cards = self.driver.find_elements(By.CSS_SELECTOR, 'a.product-card__name, a[href*="/product/"]')
                    current_count = len(cards)
                    if current_count > prev_count:
                        prev_count = current_count
                        no_new = 0
                    else:
                        no_new += 1
                    if no_new >= 3:
                        break

                # Собираем ссылки после полной прокрутки
                book_links = self.driver.find_elements(By.CSS_SELECTOR, 'a.product-card__name, a[href*="/product/"]')
                page_urls = [link.get_attribute('href') for link in book_links if link.get_attribute('href')]
                page_urls = [u for u in page_urls if u not in seen_urls]

                logger.info(f"  Новых уникальных ссылок: {len(page_urls)} (всего уникальных: {len(seen_urls) + len(page_urls)})")
                
                for i, book_url in enumerate(page_urls, 1):
                    if book_url in seen_urls:
                        continue
                    seen_urls.add(book_url)
                    try:
                        logger.info(f"    Книга {i}/{len(page_urls)}")
                        book = self._parse_book24_book(book_url)
                        if book:
                            books.append(book)
                            if len(books) % 10 == 0:
                                self._save_progress(books, 'data/raw/book24.jsonl')
                    except Exception as e:
                        logger.error(f"Ошибка книги {i}: {e}")
                        continue
            except Exception as e:
                logger.error(f"Ошибка: {e}")
                continue
        
        return books
    
    def _parse_book24_book(self, url: str) -> Optional[Dict]:
        """Парсим одну книгу на Book24"""
        try:
            self.driver.get(url)
            self.random_sleep(2, 3)
            
            book = {'url': url, 'source': 'book24'}
            
            # Название
            try:
                title = self.driver.find_element(By.CSS_SELECTOR, 'h1')
                book['title'] = title.text.strip()
            except:
                return None
            
            # Цена
            try:
                price_meta = self.driver.find_element(By.CSS_SELECTOR, 'meta[itemprop="price"]')
                price_val = price_meta.get_attribute('content')
                if price_val:
                    book['price'] = float(price_val)
            except:
                pass
            
            # Описание
            try:
                desc = self.driver.find_element(By.CSS_SELECTOR, 'div.product-about__text')
                book['description'] = desc.text.strip()
            except:
                pass
            
            # Характеристики
            try:
                char_items = self.driver.find_elements(By.CSS_SELECTOR, 'div.product-characteristic__item')
                for item in char_items:
                    try:
                        label_elem = item.find_element(By.CSS_SELECTOR, 'dt.product-characteristic__label-holder')
                        value_elem = item.find_element(By.CSS_SELECTOR, 'dd.product-characteristic__value')
                        
                        label = label_elem.text.strip().replace(':', '')
                        value = value_elem.text.strip()
                        
                        if not value or value == '-':
                            continue
                        
                        # Автор
                        if 'Автор' in label:
                            book['authors'] = value
                        # Издательство
                        elif 'Издательство' in label:
                            book['publisher'] = value
                        # Серия
                        elif 'Серия' in label:
                            book['series'] = value
                        # Возрастное ограничение
                        elif 'Возрастное ограничение' in label:
                            book['age_restrictions'] = value
                        # Год издания
                        elif 'Год издания' in label:
                            try:
                                year = int(value)
                                if year > 1000:
                                    book['year'] = year
                            except:
                                pass
                        # ISBN
                        elif 'ISBN' in label:
                            book['isbn'] = value
                        # Количество страниц
                        elif 'Количество страниц' in label:
                            try:
                                pages = int(value)
                                if pages > 0:
                                    book['pages'] = pages
                            except:
                                pass
                        # Формат
                        elif 'Формат' in label:
                            book['format'] = value
                        # Переплет
                        elif 'Переплет' in label:
                            book['binding'] = value
                        # Раздел (как жанр)
                        elif 'Раздел' in label:
                            book['genre'] = value
                    except:
                        continue
            except:
                pass
            
            return book
        except Exception as e:
            logger.error(f"Ошибка парсинга Book24: {e}")
            return None
    
    # ========== OZON ==========
    def parse_ozon(self, max_books: int = 500) -> List[Dict]:
        """Парсим Ozon через бесконечную прокрутку, пока не наберём нужное число книг."""
        books: List[Dict] = []
        seen_urls: set[str] = set()
        
        logger.info(f"Ozon: цель собрать до {max_books} книг через бесконечную прокрутку")
        
        try:
            url = "https://www.ozon.ru/category/knigi-16500/"
            self.driver.get(url)
            self.random_sleep(4, 6)
            
            prev_count = 0
            no_new_count = 0
            scroll_num = 0
            
            while len(books) < max_books:
                scroll_num += 1
                logger.info(f"Ozon: прокрутка {scroll_num}, собрано {len(books)}/{max_books}")
                
                # Прокрутка чуть дальше видимой области
                self.driver.execute_script("window.scrollBy(0, window.innerHeight * 2);")
                self.random_sleep(3, 4)
                
                links = self.driver.find_elements(By.CSS_SELECTOR, 'a[href*="/product/"]')
                current_count = len(links)
                if current_count > prev_count:
                    prev_count = current_count
                    no_new_count = 0
                else:
                    no_new_count += 1
                
                # Собираем новые ссылки
                current_urls = [link.get_attribute('href') for link in links if link.get_attribute('href')]
                new_urls = [u for u in current_urls if u not in seen_urls]
                logger.info(f"  Новых уникальных ссылок: {len(new_urls)} (всего уникальных: {len(seen_urls) + len(new_urls)})")
                
                for book_url in new_urls:
                    if len(books) >= max_books:
                        break
                    seen_urls.add(book_url)
                    try:
                        book = self._parse_ozon_book(book_url)
                        if book:
                            books.append(book)
                            if len(books) % 10 == 0:
                                self._save_progress(books, 'data/raw/ozon_books.jsonl')
                    except Exception as e:
                        logger.error(f"Ошибка книги Ozon: {e}")
                        continue
                
                if no_new_count >= 100:
                    logger.info("Достигнут конец ленты (нет новых карточек)")
                    break
            
        except Exception as e:
            logger.error(f"Ошибка Ozon: {e}")
        
        return books
    
    def _parse_ozon_book(self, url: str) -> Optional[Dict]:
        """Парсим одну книгу на Ozon"""
        try:
            self.driver.get(url)
            self.random_sleep(4, 6)
            
            book = {'url': url, 'source': 'ozon'}
            
            # Название
            try:
                title = self.driver.find_element(By.TAG_NAME, 'h1')
                book['title'] = title.text.strip()
            except:
                return None
            
            # Цена
            try:
                price = self.driver.find_element(By.CSS_SELECTOR, 'span.tsHeadline600Large')
                price_text = price.text.replace('₽', '').replace(' ', '').replace('\xa0', '').strip()
                if price_text:
                    book['price'] = float(price_text)
            except:
                pass
            
            # Описание - Ozon сложно парсить описание, пропускаем
            # try:
            #     ...
            # except:
            #     pass
            
            # Прокрутка до раздела характеристик для загрузки
            try:
                char_section = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 'div#section-characteristics'))
                )
                self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", char_section)
                self.random_sleep(1, 2)
            except:
                pass
            
            # Характеристики
            try:
                char_items = self.driver.find_elements(By.CSS_SELECTOR, 'dl.pdp_i5a')
                for item in char_items:
                    try:
                        # Название характеристики в span.pdp_a5i внутри dt.pdp_i4a
                        label_elem = item.find_element(By.CSS_SELECTOR, 'dt.pdp_i4a span.pdp_a5i')
                        value_elem = item.find_element(By.CSS_SELECTOR, 'dd.pdp_ai5')
                        
                        label = label_elem.text.strip()
                        value = value_elem.text.strip()
                        
                        if not value or value == '-':
                            continue
                        
                        # Автор
                        if 'Автор' in label and 'обложке' not in label:
                            book['authors'] = value
                        # Издательство
                        elif 'Издательство' in label:
                            book['publisher'] = value
                        # Серия
                        elif 'Серия' in label:
                            book['series'] = value
                        # Возрастные ограничения
                        elif 'Возрастные ограничения' in label:
                            book['age_restrictions'] = value
                        # Год выпуска
                        elif 'Год выпуска' in label or 'Год издания' in label:
                            try:
                                year = int(value)
                                if year > 1000:
                                    book['year'] = year
                            except:
                                pass
                        # ISBN
                        elif 'ISBN' in label:
                            book['isbn'] = value
                        # Количество страниц
                        elif 'Количество страниц' in label:
                            try:
                                pages = int(value)
                                if pages > 0:
                                    book['pages'] = pages
                            except:
                                pass
                        # Размеры
                        elif 'Размеры' in label:
                            book['format'] = value
                        # Язык издания
                        elif 'Язык издания' in label:
                            book['language'] = value
                        # Тип обложки
                        elif 'Тип обложки' in label:
                            book['binding'] = value
                    except:
                        continue
            except:
                pass
            
            return book
        except Exception as e:
            logger.error(f"Ошибка парсинга Ozon: {e}")
            return None
    
    def _save_progress(self, books: List[Dict], filepath: str):
        """Сохранить прогресс в JSONL"""
        Path(filepath).parent.mkdir(parents=True, exist_ok=True)
        with open(filepath, 'w', encoding='utf-8') as f:
            for book in books:
                f.write(json.dumps(book, ensure_ascii=False) + '\n')
        logger.info(f"💾 Сохранено {len(books)} книг в {filepath}")


def main():
    """Пример использования"""
    parser = SeleniumBookParser(headless=False)
    
    try:
        # Парсим Лабиринт
        logger.info("="*60)
        logger.info("Начинаем парсинг Лабиринта")
        logger.info("="*60)
        labirint_books = parser.parse_labirint(max_pages=2)
        parser._save_progress(labirint_books, 'data/raw/labirint.jsonl')
        logger.info(f"✓ Лабиринт: {len(labirint_books)} книг")
        
        # Парсим Читай-город
        logger.info("="*60)
        logger.info("Начинаем парсинг Читай-города")
        logger.info("="*60)
        chitai_books = parser.parse_chitai_gorod(max_pages=2)
        parser._save_progress(chitai_books, 'data/raw/chitai_gorod.jsonl')
        logger.info(f"✓ Читай-город: {len(chitai_books)} книг")
        
        # Итого
        total = len(labirint_books) + len(chitai_books)
        logger.info("="*60)
        logger.info(f"ВСЕГО: {total} книг")
        logger.info("="*60)
        
    finally:
        parser.close()


if __name__ == '__main__':
    main()
