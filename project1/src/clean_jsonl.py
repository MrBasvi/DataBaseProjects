"""
Очистка JSONL файлов:
1. Удаление записей без title или url (недоступные страницы)
2. Дедупликация по URL
"""
import json
import argparse
from pathlib import Path


def clean_jsonl_file(input_path: str):
    """Очищает JSONL файл от пустых записей и дубликатов по URL."""
    
    records = []
    seen_urls = set()
    
    # Читаем файл
    with open(input_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            
            try:
                record = json.loads(line)
            except json.JSONDecodeError as e:
                print(f"  ⚠️  Ошибка парсинга строки {line_num}: {e}")
                continue
            
            # Фильтр 1: Проверяем обязательные поля
            if not record.get('title'):
                print(f"  🗑️  Строка {line_num}: пропущена (нет title)")
                continue
            
            if not record.get('url'):
                print(f"  🗑️  Строка {line_num}: пропущена (нет url)")
                continue
            
            url = record['url']
            
            # Фильтр 2: Проверяем на дубликат по URL
            if url in seen_urls:
                print(f"  🔁 Строка {line_num}: дубликат URL {url[:60]}...")
                continue
            
            seen_urls.add(url)
            records.append(record)
    
    return records


def main():
    parser = argparse.ArgumentParser(description='Очистка JSONL файлов от пустых записей и дубликатов')
    parser.add_argument('--dir', default='data/raw', help='Директория с JSONL файлами')
    args = parser.parse_args()
    
    data_dir = Path(args.dir)
    
    if not data_dir.exists():
        print(f"❌ Директория {data_dir} не найдена")
        return
    
    jsonl_files = list(data_dir.glob('*.jsonl'))
    
    if not jsonl_files:
        print(f"❌ JSONL файлы не найдены в {data_dir}")
        return
    
    print(f"\n{'='*70}")
    print(f"ОЧИСТКА JSONL ФАЙЛОВ")
    print(f"{'='*70}\n")
    
    total_before = 0
    total_after = 0
    
    for jsonl_file in jsonl_files:
        print(f"\n📄 Обработка: {jsonl_file.name}")
        print(f"-" * 70)
        
        # Подсчитываем исходное количество строк
        with open(jsonl_file, 'r', encoding='utf-8') as f:
            original_count = sum(1 for line in f if line.strip())
        
        # Очищаем
        cleaned_records = clean_jsonl_file(str(jsonl_file))
        
        # Записываем обратно
        with open(jsonl_file, 'w', encoding='utf-8') as f:
            for record in cleaned_records:
                f.write(json.dumps(record, ensure_ascii=False) + '\n')
        
        removed = original_count - len(cleaned_records)
        total_before += original_count
        total_after += len(cleaned_records)
        
        print(f"\n  ✅ Исходно: {original_count} записей")
        print(f"  ✅ Осталось: {len(cleaned_records)} записей")
        print(f"  🗑️  Удалено: {removed} записей")
    
    print(f"\n{'='*70}")
    print(f"ИТОГО:")
    print(f"  Исходно: {total_before} записей")
    print(f"  Осталось: {total_after} записей")
    print(f"  Удалено: {total_before - total_after} записей ({(total_before - total_after) / total_before * 100:.1f}%)")
    print(f"{'='*70}\n")


if __name__ == '__main__':
    main()
