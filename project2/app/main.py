"""
Консольное приложение для сравнения SQL vs Back4app
"""
import os
from sql_connector import SQLConnector
from back4app_connector import Back4AppConnector
from tabulate import tabulate


class LogisticsApp:
    def __init__(self):
        self.sql_conn = None
        self.back4app_conn = None
        self.comparison_results = []
    
    def print_header(self):
        """Вывести заголовок приложения"""
        print("\n" + "="*70)
        print("  ЛОГИСТИЧЕСКАЯ СИСТЕМА: SQL vs BaaS (Back4app)")
        print("  Сравнение подходов к разработке баз данных")
        print("="*70 + "\n")
    
    def print_menu(self):
        """Вывести главное меню"""
        print("\n📋 ГЛАВНОЕ МЕНЮ:")
        print("-" * 70)
        print("1. Подключиться к БД (SQL и Back4app)")
        print("2. Отключиться от БД")
        print("-" * 70)
        print("3. ЗАПРОС 1: Заказы конкретного курьера (SQL + Cloud Code)")
        print("4. ЗАПРОС 2: Маршруты с анализом загруженности (SQL + Cloud Code)")
        print("5. ЗАПРОС 3: Расчет стоимости доставки (SQL + Cloud Code)")
        print("6. ЗАПРОС 4: Производительность курьеров (SQL + Cloud Code)")
        print("7. ЗАПРОС 5: История доставки (SQL + Cloud Code)")
        print("-" * 70)
        print("8. Список всех заказов")
        print("9. Список всех курьеров")
        print("-" * 70)
        print("0. Выход")
        print("\n")
    
    def setup_sql(self) -> bool:
        """Настроить подключение к SQLite"""
        print("\n🔧 Подключение к SQLite:")
        print("-" * 70)
        
        # Используем logistics.db в каталоге приложения (абсолютный путь)
        db_path = os.path.join(os.path.dirname(__file__), "logistics.db")
        print(f"БД: {db_path}")
        
        self.sql_conn = SQLConnector(db_path=db_path)
        
        return self.sql_conn.connect()
    
    def setup_back4app(self) -> bool:
        """Настроить подключение к Back4app"""
        print("\n🔧 Подключение к Back4app:")
        print("-" * 70)
        print("ℹ️  Получить ключи можно в Dashboard → Settings → Keys")
        
        app_id = input("Application ID (по умолчанию встроенный): ").strip()
        master_key = input("Master Key (по умолчанию встроенный): ").strip()
        
        # Используем встроенные значения если не введены
        if not app_id:
            app_id = "t790mwq7Bz53DeujHaRF4yfWRO0wScyQhZXwbt7b"
        if not master_key:
            master_key = "ygLz5OIbAd6IzyeZtqnrVVNREB1sH46ZD400rq24"
        
        self.back4app_conn = Back4AppConnector(app_id=app_id, master_key=master_key)
        return self.back4app_conn.connect()
    
    def connect_all(self):
        """Подключиться к обеим БД"""
        print("\n" + "="*70)
        print("ПОДКЛЮЧЕНИЕ К БАЗАМ ДАННЫХ")
        print("="*70)
        
        sql_ok = self.setup_sql()
        back4app_ok = self.setup_back4app()
        
        print("\n" + "-"*70)
        if sql_ok and back4app_ok:
            print("✅ Оба подключения успешны!")
        elif sql_ok:
            print("⚠️  Подключено только к SQL (Back4app недоступна)")
        elif back4app_ok:
            print("⚠️  Подключено только к Back4app (SQL недоступна)")
        else:
            print("❌ Не удалось подключиться к БД")
        print("-"*70)
    
    def disconnect_all(self):
        """Отключиться от БД"""
        if self.sql_conn:
            self.sql_conn.disconnect()
        if self.back4app_conn:
            self.back4app_conn.disconnect()
    
    def compare_operation(self, operation_name: str, sql_func, back4app_func, *args):
        """Выполнить одинаковую операцию в обеих БД и сравнить"""
        print("\n" + "="*70)
        print(f"📊 {operation_name}")
        print("="*70)
        
        sql_results = []
        sql_time = 0
        back4app_results = []
        back4app_time = 0
        
        # Выполнить в SQL (SQLite)
        if self.sql_conn and self.sql_conn.connection:
            print("\n🔹 SQLite:")
            try:
                sql_results, sql_time = sql_func(*args)
                print(f"   Выполнено за: {sql_time*1000:.2f} мс")
                print(f"   Результаты: {len(sql_results)} строк")
                
                if sql_results:
                    # Показать первый результат
                    headers = list(sql_results[0].keys())
                    rows = [list(row.values()) for row in sql_results[:3]]
                    print("\n   Первые результаты:")
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                    if len(sql_results) > 3:
                        print(f"   ... и еще {len(sql_results) - 3} результатов")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
        else:
            print("   ❌ Не подключено")
        
        # Выполнить в Back4app
        if self.back4app_conn and self.back4app_conn.connected:
            print("\n🔹 Back4app API:")
            try:
                back4app_results, back4app_time = back4app_func(*args)
                print(f"   Выполнено за: {back4app_time*1000:.2f} мс")
                print(f"   Результаты: {len(back4app_results)} объектов")
                
                if back4app_results:
                    # Показать первый результат
                    headers = list(back4app_results[0].keys())
                    rows = [list(row.values()) for row in back4app_results[:3]]
                    print("\n   Первые результаты:")
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                    if len(back4app_results) > 3:
                        print(f"   ... и еще {len(back4app_results) - 3} объектов")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
        else:
            print("   ❌ Не подключено")
        
        # Сравнение
        print("\n" + "-"*70)
        print("📈 СРАВНЕНИЕ:")
        print("-"*70)
        
        comparison = {
            "Операция": operation_name,
            "SQL (мс)": f"{sql_time*1000:.2f}",
            "Back4app (мс)": f"{back4app_time*1000:.2f}",
            "SQL результаты": len(sql_results),
            "Back4app результаты": len(back4app_results)
        }
        
        self.comparison_results.append(comparison)
        print(tabulate([comparison], headers="keys", tablefmt="simple"))
        
        if sql_time > 0 and back4app_time > 0:
            faster = "SQL" if sql_time < back4app_time else "Back4app"
            ratio = max(sql_time, back4app_time) / min(sql_time, back4app_time)
            print(f"\n💡 {faster} быстрее в {ratio:.1f}x раз")
    
    def operation_1_courier_orders(self):
        """ЗАПРОС 1: Заказы курьера"""
        try:
            courier_id = input("\nВведите ID курьера (или Enter для первого курьера): ").strip()
            
            print("\n" + "="*70)
            print("📊 ЗАПРОС 1: Заказы курьера")
            print("="*70)
            
            # SQL результаты
            if self.sql_conn and self.sql_conn.connection:
                print("\n🔹 SQLite (заказы курьера):")
                try:
                    import sqlite3
                    cursor = self.sql_conn.connection.cursor()
                    sql = """
                    SELECT 
                        o.order_number,
                        o.recipient_name,
                        o.order_status,
                        COALESCE(SUM(p.weight_kg * oi.quantity), 0) AS total_weight_kg,
                        o.delivery_cost,
                        o.urgency_level,
                        (SELECT COUNT(*) FROM tracking_events te WHERE te.order_id = o.id) AS tracking_events_count
                    FROM orders o
                    LEFT JOIN order_items oi ON o.id = oi.order_id
                    LEFT JOIN products p ON oi.product_id = p.id
                    WHERE o.courier_id = ?
                    GROUP BY o.id
                    ORDER BY o.order_number
                    """
                    cursor.execute(sql, (courier_id or 1,))
                    results = [dict(zip([d[0] for d in cursor.description], row)) for row in cursor.fetchall()]
                    
                    if results:
                        headers = list(results[0].keys())
                        rows = [list(row.values()) for row in results]
                        print(tabulate(rows, headers=headers, tablefmt="simple"))
                    else:
                        print("   (нет данных)")
                except Exception as e:
                    print(f"   ❌ Ошибка: {e}")
            
            # Back4app результаты
            if self.back4app_conn and self.back4app_conn.connected:
                print("\n🔹 Back4app (Cloud Code query1_courierOrders):")
                try:
                    import requests
                    
                    back4app_courier_id = None
                    if courier_id:
                        # Получаем objectId курьера по SQL id
                        url = f"{self.back4app_conn.base_url}/parse/classes/Courier?limit=1000"
                        resp = requests.get(url, headers=self.back4app_conn.headers, timeout=10)
                        couriers = resp.json().get("results", [])
                        # Находим курьера по порядковому номеру (SQL ID)
                        try:
                            sql_id = int(courier_id)
                            if 0 < sql_id <= len(couriers):
                                back4app_courier_id = couriers[sql_id - 1]["objectId"]
                        except:
                            pass
                    else:
                        # Получим первого курьера
                        url = f"{self.back4app_conn.base_url}/parse/classes/Courier?limit=1"
                        resp = requests.get(url, headers=self.back4app_conn.headers, timeout=10)
                        couriers = resp.json().get("results", [])
                        if couriers:
                            back4app_courier_id = couriers[0]["objectId"]
                    
                    if back4app_courier_id:
                        # Вызываем Cloud Code функцию
                        url = f"{self.back4app_conn.base_url}/parse/functions/query1_courierOrders"
                        resp = requests.post(url, json={"courierId": back4app_courier_id}, 
                                           headers=self.back4app_conn.headers, timeout=10)
                        results = resp.json().get("result", [])
                        
                        if results:
                            headers = list(results[0].keys())
                            rows = [list(row.values()) for row in results]
                            print(tabulate(rows, headers=headers, tablefmt="simple"))
                        else:
                            print("   (нет данных)")
                    else:
                        print("   (курьер не найден)")
                except Exception as e:
                    print(f"   ❌ Ошибка: {e}")
        except ValueError:
            print("❌ Некорректный ID")
    
    def operation_2_routes(self):
        """ЗАПРОС 2: Маршруты с загруженностью"""
        print("\n" + "="*70)
        print("📊 ЗАПРОС 2: Маршруты с анализом загруженности")
        print("="*70)
        
        # SQL результаты
        if self.sql_conn and self.sql_conn.connection:
            print("\n🔹 SQLite (топ маршруты):")
            try:
                cursor = self.sql_conn.connection.cursor()
                sql = """
                SELECT 
                    r.id,
                    r.route_date,
                    COUNT(DISTINCT rs.id) AS total_stops,
                    COALESCE(SUM(p.weight_kg * oi.quantity), 0) AS total_weight_kg,
                    v.capacity_kg,
                    ROUND(100.0 * COALESCE(SUM(p.weight_kg * oi.quantity), 0) / NULLIF(v.capacity_kg, 0), 2) AS load_percent
                FROM routes r
                LEFT JOIN route_stops rs ON r.id = rs.route_id
                LEFT JOIN orders o ON rs.order_id = o.id
                LEFT JOIN order_items oi ON o.id = oi.order_id
                LEFT JOIN products p ON oi.product_id = p.id
                LEFT JOIN couriers c ON r.courier_id = c.id
                LEFT JOIN vehicles v ON c.vehicle_id = v.id
                GROUP BY r.id
                ORDER BY load_percent DESC
                LIMIT 5
                """
                cursor.execute(sql)
                results = [dict(zip([d[0] for d in cursor.description], row)) for row in cursor.fetchall()]
                
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results]
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
        
        # Back4app результаты
        if self.back4app_conn and self.back4app_conn.connected:
            print("\n🔹 Back4app (Cloud Code query2_routesLoad):")
            try:
                import requests
                url = f"{self.back4app_conn.base_url}/parse/functions/query2_routesLoad"
                resp = requests.post(url, json={}, headers=self.back4app_conn.headers, timeout=10)
                results = resp.json().get("result", [])
                
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results[:5]]
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
    
    def operation_3_delivery_cost(self):
        """ЗАПРОС 3: Расчет стоимости доставки"""
        print("\n" + "="*70)
        print("📊 ЗАПРОС 3: Расчет стоимости доставки")
        print("="*70)
        
        # SQL результаты (через SQLConnector)
        if self.sql_conn and self.sql_conn.connection:
            print("\n🔹 SQLite (стоимость доставки):")
            try:
                results, _ = self.sql_conn.list_delivery_costs_last7days()
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results]
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
        
        # Back4app результаты (через Back4AppConnector)
        if self.back4app_conn and self.back4app_conn.connected:
            print("\n🔹 Back4app (Cloud Code query3_deliveryPricing):")
            try:
                results, _ = self.back4app_conn.get_delivery_costs_last7days()
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results]
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
    
    def operation_4_performance(self):
        """ЗАПРОС 4: Производительность курьеров"""
        print("\n" + "="*70)
        print("📊 ЗАПРОС 4: Производительность курьеров")
        print("="*70)
        
        # SQL результаты (через SQLConnector)
        if self.sql_conn and self.sql_conn.connection:
            print("\n🔹 SQLite (топ курьеры по рейтингу):")
            try:
                results, _ = self.sql_conn.get_courier_performance()
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results[:5]]
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
        
        # Back4app результаты (через Back4AppConnector)
        if self.back4app_conn and self.back4app_conn.connected:
            print("\n🔹 Back4app (Cloud Code query4_courierPerformance):")
            try:
                results, _ = self.back4app_conn.get_courier_performance()
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results[:5]]
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
    
    def operation_5_delivery_history(self):
        """ЗАПРОС 5: История доставки"""
        print("\n" + "="*70)
        print("📊 ЗАПРОС 5: История доставки (за 30 дней)")
        print("="*70)
        
        # SQL результаты
        if self.sql_conn and self.sql_conn.connection:
            print("\n🔹 SQLite (последние события):")
            try:
                cursor = self.sql_conn.connection.cursor()
                sql = """
                SELECT 
                    o.order_number,
                    o.recipient_name,
                    te.event_type,
                    te.event_timestamp,
                    o.order_status,
                    u.username AS courier_name
                FROM tracking_events te
                LEFT JOIN orders o ON te.order_id = o.id
                LEFT JOIN couriers c ON o.courier_id = c.id
                LEFT JOIN users u ON c.user_id = u.id
                WHERE datetime(o.created_at) >= datetime('now', '-30 days')
                ORDER BY o.id, te.event_timestamp
                LIMIT 5
                """
                cursor.execute(sql)
                results = [dict(zip([d[0] for d in cursor.description], row)) for row in cursor.fetchall()]
                
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results]
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
        
        # Back4app результаты
        if self.back4app_conn and self.back4app_conn.connected:
            print("\n🔹 Back4app (Cloud Code query5_deliveryHistory):")
            try:
                import requests
                url = f"{self.back4app_conn.base_url}/parse/functions/query5_deliveryHistory"
                resp = requests.post(url, json={}, headers=self.back4app_conn.headers, timeout=10)
                results = resp.json().get("result", [])
                
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results[:5]]
                    print(tabulate(rows, headers=headers, tablefmt="simple"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
    
    def show_all_orders(self):
        """Показать все заказы"""
        print("\n" + "="*70)
        print("📦 ВСЕ ЗАКАЗЫ")
        print("="*70)
        
        if self.sql_conn and self.sql_conn.connection:
            print("\n🔹 SQLite:")
            orders, _ = self.sql_conn.list_all_orders()
            if orders:
                headers = list(orders[0].keys())
                rows = [list(row.values()) for row in orders]
                print(tabulate(rows, headers=headers, tablefmt="grid"))
        
        if self.back4app_conn and self.back4app_conn.connected:
            print("\n🔹 Back4app (Cloud Code query6_listOrders):")
            try:
                import requests
                url = f"{self.back4app_conn.base_url}/parse/functions/query6_listOrders"
                resp = requests.post(url, json={}, headers=self.back4app_conn.headers, timeout=10)
                results = resp.json().get("result", [])
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results]
                    print(tabulate(rows, headers=headers, tablefmt="grid"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
    
    def show_all_couriers(self):
        """Показать всех курьеров"""
        print("\n" + "="*70)
        print("👥 ВСЕ КУРЬЕРЫ")
        print("="*70)
        
        if self.sql_conn and self.sql_conn.connection:
            print("\n🔹 SQLite:")
            couriers, _ = self.sql_conn.list_all_couriers()
            if couriers:
                headers = list(couriers[0].keys())
                rows = [list(row.values()) for row in couriers]
                print(tabulate(rows, headers=headers, tablefmt="grid"))
        
        if self.back4app_conn and self.back4app_conn.connected:
            print("\n🔹 Back4app (Cloud Code query7_listCouriers):")
            try:
                import requests
                url = f"{self.back4app_conn.base_url}/parse/functions/query7_listCouriers"
                resp = requests.post(url, json={}, headers=self.back4app_conn.headers, timeout=10)
                results = resp.json().get("result", [])
                if results:
                    headers = list(results[0].keys())
                    rows = [list(row.values()) for row in results]
                    print(tabulate(rows, headers=headers, tablefmt="grid"))
                else:
                    print("   (нет данных)")
            except Exception as e:
                print(f"   ❌ Ошибка: {e}")
    
    def show_comparison_summary(self):
        """Показать сводку сравнения"""
        if not self.comparison_results:
            print("\n⚠️  Операции еще не выполнялись")
            return
        
        print("\n" + "="*70)
        print("📊 СВОДКА СРАВНЕНИЯ")
        print("="*70)
        print(tabulate(self.comparison_results, headers="keys", tablefmt="grid"))
    
    def run(self):
        """Главный цикл приложения"""
        self.print_header()
        
        while True:
            self.print_menu()
            choice = input("Выберите операцию (0-9): ").strip()
            
            if choice == "1":
                self.connect_all()
            elif choice == "2":
                self.disconnect_all()
            elif choice == "3":
                self.operation_1_courier_orders()
            elif choice == "4":
                self.operation_2_routes()
            elif choice == "5":
                self.operation_3_delivery_cost()
            elif choice == "6":
                self.operation_4_performance()
            elif choice == "7":
                self.operation_5_delivery_history()
            elif choice == "8":
                self.show_all_orders()
            elif choice == "9":
                self.show_all_couriers()
            elif choice == "0":
                print("\n👋 До свидания!")
                self.disconnect_all()
                break
            else:
                print("\n❌ Некорректный выбор")
            
            input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    app = LogisticsApp()
    app.run()
