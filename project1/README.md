# Каталог книг (минимум команд)

Стек: SQLite + FastAPI + React + Docker. Ниже только то, что нужно, чтобы запустить сбор, загрузку и веб.

## 1. Собрать данные (Selenium)

```powershell
# все магазины
python run_selenium_parser.py

# конкретный магазин
python run_selenium_parser.py --store labirint
python run_selenium_parser.py --store ozon
python run_selenium_parser.py --store book24
python run_selenium_parser.py --store chitai-gorod
```

Результат: JSONL файлы в `data/raw/` (ozon_books.jsonl, labirint.jsonl, chitai_gorod.jsonl, book24.jsonl).

## 2. Загрузить в БД

```powershell
python src/load_to_db.py --db sqlite:///encyclopedia.db --inputs data/raw/ozon_books.jsonl data/raw/labirint.jsonl data/raw/chitai_gorod.jsonl data/raw/book24.jsonl
```

## 3. Удалить дубликаты по ISBN

```powershell
python src/dedupe_isbn_only.py --db sqlite:///encyclopedia.db
```

## 4. Запустить фронт + API в Docker

```powershell
docker compose up -d --build
```

Открыть: http://localhost:5173 (UI) и http://localhost:8000/docs (API docs).

## 5. Остановить

```powershell
docker compose down
```

## API эндпоинты
- GET /search
- GET /product/{id}
- GET /genres

