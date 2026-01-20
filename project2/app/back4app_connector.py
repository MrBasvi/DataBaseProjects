"""
Back4app коннектор для логистической системы (BaaS API)
Mongo/Parse REST, агрегаты через /aggregate
"""
import requests
import time
import json
from typing import List, Dict, Tuple


class Back4AppConnector:
    def __init__(self, app_id: str, master_key: str):
        self.app_id = app_id
        self.master_key = master_key
        self.base_url = "https://parseapi.back4app.com"
        self.headers = {
            "X-Parse-Application-Id": app_id,
            "X-Parse-Master-Key": master_key,
            "Content-Type": "application/json"
        }
        self.last_query_time = 0
        self.connected = False

    def connect(self) -> bool:
        """Проверка доступности API"""
        try:
            response = requests.get(
                f"{self.base_url}/parse/classes/orders",
                headers=self.headers,
                timeout=5
            )
            if response.status_code in [200, 400]:
                self.connected = True
                print("[OK] Подключено к Back4app")
                return True
            print(f"[ERROR] Ошибка подключения: HTTP {response.status_code}")
            return False
        except Exception as e:
            print(f"[ERROR] Ошибка подключения: {e}")
            return False

    def disconnect(self):
        self.connected = False
        print("[DISCONNECT] Отключено от Back4app")

    def _make_request(self, url: str, params: Dict = None) -> Tuple[Dict, float]:
        if not self.connected:
            return {}, 0
        try:
            start = time.time()
            resp = requests.get(url, headers=self.headers, params=params, timeout=8)
            elapsed = time.time() - start
            self.last_query_time = elapsed
            if resp.status_code in [200, 201]:
                return resp.json(), elapsed
            print(f"⚠️  HTTP {resp.status_code}: {resp.text[:120]}")
            return {"results": []}, elapsed
        except Exception as e:
            print(f"❌ Ошибка запроса: {e}")
            return {"results": []}, 0

    def _find(self, class_name: str, where: Dict = None, limit: int = 1000, order: str = None) -> Tuple[List[Dict], float]:
        params = {"limit": limit}
        if where:
            params["where"] = json.dumps(where)
        if order:
            params["order"] = order
        url = f"{self.base_url}/parse/classes/{class_name}"
        result, elapsed = self._make_request(url, params)
        return result.get("results", []), elapsed

    def _aggregate(self, class_name: str, pipeline: List[Dict]) -> Tuple[List[Dict], float]:
        params = {"pipeline": json.dumps(pipeline)}
        url = f"{self.base_url}/parse/classes/{class_name}/aggregate"
        result, elapsed = self._make_request(url, params)
        return result.get("results", []), elapsed

    # === ОПЕРАЦИЯ 1: Заказы курьера с подсчетом событий ===
    def get_courier_orders(self, courier_id: int) -> Tuple[List[Dict], float]:
        # Найти курьера по порядковому номеру (1, 2, 3)
        couriers, _ = self._find("couriers", limit=1000)
        sorted_couriers = sorted(couriers, key=lambda c: c.get("username", ""))
        if courier_id < 1 or courier_id > len(sorted_couriers):
            return [], 0
        
        courier = sorted_couriers[courier_id - 1]
        courier_oid = courier.get("objectId")
        
        # Найти все заказы этого курьера
        orders, elapsed_orders = self._find("orders", {"courier_id": courier_oid}, limit=1000)
        
        # Для каждого заказа подсчитать события
        formatted = []
        for o in orders:
            order_oid = o.get("objectId")
            events, _ = self._find("tracking_events", {"order_id": order_oid}, limit=1000)
            last_event = max((e.get("event_timestamp") for e in events), default="N/A")
            
            formatted.append({
                "id": order_oid,
                "order_number": o.get("order_number", "N/A"),
                "order_status": o.get("order_status", "N/A"),
                "delivery_cost": o.get("delivery_cost", 0),
                "courier_name": courier.get("username", "N/A"),
                "event_count": len(events),
                "last_event": last_event
            })
        return formatted, elapsed_orders

    # === ОПЕРАЦИЯ 2: Маршруты с загруженностью (по остановкам) ===
    def get_route_optimization(self) -> Tuple[List[Dict], float]:
        routes, elapsed_routes = self._find("routes", limit=1000)
        
        formatted = []
        for r in routes:
            rid = r.get("objectId")
            courier_oid = r.get("courier_id")
            
            # Подсчитать остановки для этого маршрута
            stops, _ = self._find("route_stops", {"route_id": rid}, limit=1000)
            orders_count = len(stops)
            
            # Найти курьера
            courier_name = "N/A"
            vehicle_type = "N/A"
            if courier_oid:
                couriers, _ = self._find("couriers", {"objectId": courier_oid}, limit=1)
                if couriers:
                    courier_name = couriers[0].get("username", "N/A")
                    vehicle_type = couriers[0].get("vehicle_type", "N/A")
            
            capacity_kg = r.get("capacity_kg", 0)
            total_weight = r.get("total_weight_kg", 0)
            load_pct = round(100.0 * total_weight / capacity_kg, 2) if capacity_kg > 0 else 0
            
            formatted.append({
                "id": rid,
                "courier_name": courier_name,
                "vehicle_type": vehicle_type,
                "route_status": r.get("route_status", "N/A"),
                "orders_count": orders_count,
                "total_weight_kg": total_weight,
                "capacity_kg": capacity_kg,
                "load_percentage": load_pct,
                "route_date": r.get("route_date", "N/A")
            })
        return formatted, elapsed_routes

    # === ОПЕРАЦИЯ 3: Расчет стоимости доставки ===
    def get_delivery_cost_calculation(self, order_id: int) -> Tuple[List[Dict], float]:
        """Вызов Cloud Code функции query3_deliveryPricing"""
        try:
            start = time.time()
            response = requests.post(
                f"{self.base_url}/functions/query3_deliveryPricing",
                headers=self.headers,
                json={"orderId": order_id},
                timeout=10
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                result = response.json().get('result', [])
                # Преобразуем в формат, совместимый с SQL
                formatted = []
                for item in result:
                    formatted.append({
                        "orderNumber": item.get("orderNumber"),
                        "totalItems": item.get("totalItems"),
                        "totalWeightKg": item.get("totalWeightKg"),
                        "calculatedCost": item.get("calculatedCost"),
                        "actualCost": item.get("actualCost")
                    })
                return formatted, elapsed
            return [], elapsed
        except Exception as e:
            print(f"[ERROR] Query 3: {e}")
            return [], 0

    # === ОПЕРАЦИЯ 4: Производительность курьеров ===
    def get_courier_performance(self) -> Tuple[List[Dict], float]:
        """Вызов Cloud Code функции query4_courierPerformance"""
        try:
            start = time.time()
            response = requests.post(
                f"{self.base_url}/parse/functions/query4_courierPerformance",
                headers=self.headers,
                json={},
                timeout=10
            )
            elapsed = time.time() - start
            
            if response.status_code == 200:
                result = response.json().get('result', [])
                # Преобразуем в SQL-совместимый формат и порядок полей
                formatted = []
                for item in result:
                    formatted.append({
                        "id": item.get("courierId"),
                        "username": item.get("username"),
                        "status": item.get("status", ""),
                        "rating": item.get("rating", 0),
                        "completed_orders": item.get("completedOrders", 0),
                        "pending_orders": item.get("pendingOrders", 0),
                        "total_revenue": item.get("totalRevenue", 0),
                        "vehicle_type": item.get("vehicleType", ""),
                        "license_plate": item.get("licensePlate", "")
                    })
                return formatted, elapsed
            return [], elapsed
        except Exception as e:
            print(f"[ERROR] Query 4: {e}")
            return [], 0

    def get_delivery_costs_last7days(self) -> Tuple[List[Dict], float]:
        """Список расчетов доставки (последние 7 дней) через Cloud Code query3_deliveryPricing"""
        if not self.connected:
            return [], 0
        try:
            start = time.time()
            response = requests.post(
                f"{self.base_url}/parse/functions/query3_deliveryPricing",
                headers=self.headers,
                json={},
                timeout=10
            )
            elapsed = time.time() - start
            if response.status_code == 200:
                result = response.json().get('result', [])
                formatted = []
                for item in result:
                    # Выравниваем имена и порядок под SQL
                    formatted.append({
                        "order_number": item.get("orderNumber"),
                        "delivery_city": item.get("deliveryCity"),
                        "total_items": item.get("totalItems", 0),
                        "total_weight_kg": item.get("totalWeightKg", 0.0),
                        "calculated_cost": item.get("calculatedCost", 0.0),
                        "actual_cost": item.get("actualCost", 0.0),
                    })
                return formatted, elapsed
            return [], elapsed
        except Exception as e:
            print(f"[ERROR] Query 3 list: {e}")
            return [], 0

    # === ОПЕРАЦИЯ 5: История доставки ===
    def get_delivery_history(self, order_id: int) -> Tuple[List[Dict], float]:
        # Найти заказ по номеру для получения objectId
        order_number = f"ORD-2026-{order_id:03d}"
        orders, _ = self._find("orders", {"order_number": order_number}, limit=1)
        if not orders:
            return [], 0
        order_oid = orders[0].get("objectId")
        
        events, elapsed = self._find("tracking_events", {"order_id": order_oid}, limit=1000, order="event_timestamp")
        formatted = []
        prev_time = None
        
        from datetime import datetime
        for ev in events:
            curr_time_str = ev.get("event_timestamp")
            minutes_since = "-"
            
            # Вычислить разницу во времени с предыдущим событием
            if prev_time:
                try:
                    # Parse ISO datetime strings
                    curr_dt = datetime.fromisoformat(curr_time_str.replace('Z', '+00:00'))
                    prev_dt = datetime.fromisoformat(prev_time.replace('Z', '+00:00'))
                    delta = curr_dt - prev_dt
                    minutes_since = int(delta.total_seconds() / 60)
                except:
                    minutes_since = "-"
            
            formatted.append({
                "id": ev.get("objectId"),
                "order_id": order_id,
                "event_type": ev.get("event_type"),
                "event_timestamp": curr_time_str,
                "coordinates": ev.get("coordinates", "N/A"),
                "prev_timestamp": prev_time if prev_time else "",
                "minutes_since_prev": minutes_since,
                "notes": ev.get("notes", "")
            })
            prev_time = curr_time_str
        return formatted, elapsed

    # === Дополнительные операции ===
    def list_all_orders(self) -> Tuple[List[Dict], float]:
        """Получить список всех заказов через Cloud Code query6_listOrders"""
        try:
            import time
            start = time.time()
            url = f"{self.base_url}/parse/functions/query6_listOrders"
            resp = requests.post(url, json={}, headers=self.headers, timeout=10)
            elapsed = time.time() - start
            
            if resp.status_code == 200:
                results = resp.json().get("result", [])
                # Переименовать поля для совместимости с SQL результатами
                formatted = []
                for r in results:
                    formatted.append({
                        "id": r.get("orderNumber", "N/A"),  # используем orderNumber как идентификатор
                        "order_number": r.get("orderNumber", "N/A"),
                        "order_status": r.get("orderStatus", "N/A"),
                        "delivery_cost": r.get("deliveryCost", 0),
                        "urgency_level": r.get("urgencyLevel", "N/A"),
                        "courier": r.get("courierUsername", "N/A")
                    })
                return formatted, elapsed
            return [], elapsed
        except Exception as e:
            print(f"❌ Ошибка вызова Cloud Code: {e}")
            return [], 0

    def list_all_couriers(self) -> Tuple[List[Dict], float]:
        """Получить список всех курьеров через Cloud Code query7_listCouriers"""
        try:
            import time
            start = time.time()
            url = f"{self.base_url}/parse/functions/query7_listCouriers"
            resp = requests.post(url, json={}, headers=self.headers, timeout=10)
            elapsed = time.time() - start
            
            if resp.status_code == 200:
                results = resp.json().get("result", [])
                # Переименовать поля для совместимости с SQL результатами
                formatted = []
                for r in results:
                    formatted.append({
                        "id": r.get("courierId", "N/A"),
                        "username": r.get("username", "N/A"),
                        "rating": r.get("rating", 0),
                        "vehicle_type": r.get("vehicleType", "N/A"),
                        "status": r.get("status", "N/A")
                    })
                return formatted, elapsed
            return [], elapsed
        except Exception as e:
            print(f"❌ Ошибка вызова Cloud Code: {e}")
            return [], 0