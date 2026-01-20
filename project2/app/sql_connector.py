"""
SQLite коннектор для логистической системы
"""
import sqlite3
import time
from typing import List, Dict, Tuple
from pathlib import Path


class SQLConnector:
    def __init__(self, db_path='logistics.db'):
        """Инициализация подключения к SQLite"""
        self.db_path = db_path
        self.connection = None
        self.last_query_time = 0
    
    def connect(self) -> bool:
        """Подключение к БД"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Для dict-like доступа
            print(f"[OK] Подключено к SQLite: {self.db_path}")
            return True
        except Exception as e:
            print(f"[ERROR] Ошибка подключения: {e}")
            return False
    
    def disconnect(self):
        """Отключение от БД"""
        if self.connection:
            self.connection.close()
            print("[DISCONNECT] Отключено от SQLite")
    
    def execute_query(self, query: str) -> Tuple[List[Dict], float]:
        """Выполнить запрос и вернуть результат с временем выполнения"""
        if not self.connection:
            return [], 0
        
        try:
            start_time = time.time()
            cursor = self.connection.cursor()
            cursor.execute(query)
            results = cursor.fetchall()
            elapsed_time = time.time() - start_time
            self.last_query_time = elapsed_time
            # Конвертировать Row объекты в обычные dict
            results_dict = [dict(row) for row in results]
            cursor.close()
            return results_dict, elapsed_time
        except Exception as e:
            print(f"[ERROR] Ошибка запроса: {e}")
            return [], 0
    
    # === ОПЕРАЦИЯ 1: Заказы курьера ===
    def get_courier_orders(self, courier_id: int) -> Tuple[List[Dict], float]:
        """Получить все заказы конкретного курьера с историей"""
        query = f"""
        SELECT 
            o.id,
            o.order_number,
            o.order_status,
            o.delivery_cost,
            u.username as courier_name,
            COUNT(te.id) as event_count,
            MAX(te.event_timestamp) as last_event
        FROM orders o
        LEFT JOIN couriers c ON o.courier_id = c.id
        LEFT JOIN users u ON c.user_id = u.id
        LEFT JOIN tracking_events te ON o.id = te.order_id
        WHERE o.courier_id = {courier_id}
        GROUP BY o.id, u.username
        ORDER BY o.id;
        """
        return self.execute_query(query)
    
    # === ОПЕРАЦИЯ 2: Маршруты с загруженностью ===
    def get_route_optimization(self) -> Tuple[List[Dict], float]:
        """Получить маршруты с расчетом загруженности транспорта"""
        query = """
        SELECT 
            r.id,
            u.username as courier_name,
            v.vehicle_type,
            r.route_status,
            COUNT(DISTINCT o.id) as orders_count,
            COALESCE(SUM(p.weight_kg * oi.quantity), 0) as total_weight_kg,
            v.capacity_kg,
            ROUND(100.0 * COALESCE(SUM(p.weight_kg * oi.quantity), 0) / v.capacity_kg, 2) as load_percentage,
            r.route_date
        FROM routes r
        LEFT JOIN couriers c ON r.courier_id = c.id
        LEFT JOIN users u ON c.user_id = u.id
        LEFT JOIN vehicles v ON c.vehicle_id = v.id
        LEFT JOIN route_stops rs ON r.id = rs.route_id
        LEFT JOIN orders o ON rs.order_id = o.id
        LEFT JOIN order_items oi ON o.id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.id
        GROUP BY r.id, u.username, v.vehicle_type, v.capacity_kg, r.route_status, r.route_date
        ORDER BY load_percentage DESC;
        """
        return self.execute_query(query)
    
    # === ОПЕРАЦИЯ 3: Расчет стоимости доставки ===
    def get_delivery_cost_calculation(self, order_id: int) -> Tuple[List[Dict], float]:
        """Получить детальный расчет стоимости доставки"""
        query = f"""
        SELECT 
            o.id,
            o.order_number,
            COALESCE(SUM(oi.quantity), 0) AS total_items,
            COALESCE(SUM(p.weight_kg * oi.quantity), 0) AS total_weight_kg,
            o.urgency_level,
            (SELECT base_price FROM delivery_pricing dp 
             WHERE dp.warehouse_id = o.sender_warehouse_id 
             AND dp.destination_city = o.delivery_city LIMIT 1) AS base_price,
            (SELECT price_per_kg FROM delivery_pricing dp 
             WHERE dp.warehouse_id = o.sender_warehouse_id 
             AND dp.destination_city = o.delivery_city LIMIT 1) AS price_per_kg,
            (SELECT urgency_multiplier FROM delivery_pricing dp 
             WHERE dp.warehouse_id = o.sender_warehouse_id 
             AND dp.destination_city = o.delivery_city LIMIT 1) AS urgency_multiplier,
            ROUND(COALESCE(SUM(p.weight_kg * oi.quantity), 0) * 
                  COALESCE((SELECT price_per_kg FROM delivery_pricing dp 
                            WHERE dp.warehouse_id = o.sender_warehouse_id 
                            AND dp.destination_city = o.delivery_city LIMIT 1), 0), 2) AS weight_cost,
            ROUND((COALESCE((SELECT base_price FROM delivery_pricing dp 
                             WHERE dp.warehouse_id = o.sender_warehouse_id 
                             AND dp.destination_city = o.delivery_city LIMIT 1), 0) + 
                   COALESCE(SUM(p.weight_kg * oi.quantity), 0) * 
                   COALESCE((SELECT price_per_kg FROM delivery_pricing dp 
                             WHERE dp.warehouse_id = o.sender_warehouse_id 
                             AND dp.destination_city = o.delivery_city LIMIT 1), 0)) * 
                  COALESCE((SELECT urgency_multiplier FROM delivery_pricing dp 
                            WHERE dp.warehouse_id = o.sender_warehouse_id 
                            AND dp.destination_city = o.delivery_city LIMIT 1), 1), 2) AS calculated_cost,
            o.delivery_cost AS actual_cost
        FROM orders o
        LEFT JOIN order_items oi ON o.id = oi.order_id
        LEFT JOIN products p ON oi.product_id = p.id
        WHERE o.id = {order_id}
        GROUP BY o.id, o.order_number, o.urgency_level, o.delivery_cost, o.sender_warehouse_id, o.delivery_city;
        """
        return self.execute_query(query)
    
    # === ОПЕРАЦИЯ 4: Производительность курьеров ===
    def get_courier_performance(self) -> Tuple[List[Dict], float]:
        """Получить аналитику производительности курьеров"""
        query = """
        SELECT 
            c.id,
            u.username,
            c.status,
            c.rating,
            (SELECT COUNT(*) FROM orders WHERE courier_id = c.id AND order_status = 'delivered') AS completed_orders,
            (SELECT COUNT(*) FROM orders WHERE courier_id = c.id AND order_status = 'pending') AS pending_orders,
            COALESCE((SELECT SUM(delivery_cost) FROM orders WHERE courier_id = c.id AND order_status = 'delivered' AND datetime(created_at) >= datetime('now', '-7 days')), 0) AS total_revenue,
            v.vehicle_type,
            v.license_plate
        FROM couriers c
        LEFT JOIN users u ON c.user_id = u.id
        LEFT JOIN vehicles v ON c.vehicle_id = v.id
        ORDER BY c.rating DESC, completed_orders DESC, total_revenue DESC, u.username ASC;
        """
        return self.execute_query(query)
    
    # === ОПЕРАЦИЯ 5: История доставок ===
    def get_delivery_history(self, order_id: int) -> Tuple[List[Dict], float]:
        """Получить полную историю доставки с временем между событиями"""
        query = f"""
        SELECT 
            te.id,
            o.order_number,
            te.event_type,
            te.event_timestamp,
            te.coordinates,
            LAG(te.event_timestamp) OVER (ORDER BY te.event_timestamp) as prev_timestamp,
            CAST(((julianday(te.event_timestamp) - julianday(LAG(te.event_timestamp) OVER (ORDER BY te.event_timestamp))) * 24 * 60) AS INTEGER) as minutes_since_prev,
            te.notes
        FROM tracking_events te
        LEFT JOIN orders o ON te.order_id = o.id
        WHERE te.order_id = {order_id}
        ORDER BY te.event_timestamp;
        """
        return self.execute_query(query)
    
    # === Дополнительные операции ===
    def list_all_orders(self) -> Tuple[List[Dict], float]:
        """Получить список всех заказов"""
        query = """
        SELECT 
            o.id, 
            o.order_number, 
            o.order_status, 
            o.delivery_cost,
            o.urgency_level,
            u.username as courier
        FROM orders o
        LEFT JOIN couriers c ON o.courier_id = c.id
        LEFT JOIN users u ON c.user_id = u.id
        ORDER BY o.id;
        """
        return self.execute_query(query)
    
    def list_all_couriers(self) -> Tuple[List[Dict], float]:
        """Получить список всех курьеров"""
        query = """
        SELECT 
            c.id,
            u.username,
            c.rating,
            v.vehicle_type,
            c.status
        FROM couriers c
        LEFT JOIN users u ON c.user_id = u.id
        LEFT JOIN vehicles v ON c.vehicle_id = v.id
        ORDER BY c.rating DESC;
        """
        return self.execute_query(query)

    def list_delivery_costs_last7days(self) -> Tuple[List[Dict], float]:
        """Расчет стоимости доставки для всех заказов за последние 7 дней (в стиле Query 3)"""
        query = """
        SELECT 
            o.order_number,
            o.delivery_city,
            COALESCE((SELECT SUM(oi.quantity) FROM order_items oi WHERE oi.order_id = o.id), 0) AS total_items,
            COALESCE((SELECT SUM(p.weight_kg * oi.quantity) FROM order_items oi JOIN products p ON oi.product_id = p.id WHERE oi.order_id = o.id), 0) AS total_weight_kg,
            COALESCE((SELECT base_price FROM delivery_pricing dp WHERE dp.warehouse_id = o.sender_warehouse_id AND dp.destination_city = o.delivery_city ORDER BY dp.base_price, dp.price_per_kg LIMIT 1), 0) +
            COALESCE((SELECT SUM(p.weight_kg * oi.quantity) FROM order_items oi JOIN products p ON oi.product_id = p.id WHERE oi.order_id = o.id), 0) *
            COALESCE((SELECT price_per_kg FROM delivery_pricing dp WHERE dp.warehouse_id = o.sender_warehouse_id AND dp.destination_city = o.delivery_city ORDER BY dp.base_price, dp.price_per_kg LIMIT 1), 0) AS calculated_cost,
            o.delivery_cost AS actual_cost
        FROM orders o
        WHERE datetime(o.created_at) >= datetime('now', '-7 days')
        ORDER BY o.order_number;
        """
        return self.execute_query(query)
