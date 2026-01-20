-- =====================================================
-- СЛОЖНЫЕ ЗАПРОСЫ ДЛЯ БИЗНЕС-ЛОГИКИ (SQLite)
-- Система логистики и управления доставками
-- Все функции даты/времени переведены на sqlite datetime()/date()
-- Имена столбцов синхронизированы со схемой schema.sql
-- =====================================================

-- ЗАПРОС 1: Заказы курьера с количеством событий трекинга
-- 3НФ: total_weight_kg вычисляется через JOIN с order_items
-- 3НФ: total_deliveries вычисляется как COUNT завершенных заказов
SELECT 
    o.order_number,
    o.recipient_name,
    o.order_status,
    COALESCE(SUM(p.weight_kg * oi.quantity), 0) AS total_weight_kg,
    o.delivery_cost,
    o.urgency_level,
    o.created_at,
    COUNT(DISTINCT te.id) AS tracking_events_count,
    (SELECT COUNT(*) FROM orders WHERE courier_id = c.id AND order_status = 'delivered') AS total_deliveries,
    c.rating
FROM orders o
LEFT JOIN order_items oi ON o.id = oi.order_id
LEFT JOIN products p ON oi.product_id = p.id
LEFT JOIN tracking_events te ON te.order_id = o.id
LEFT JOIN couriers c ON o.courier_id = c.id
WHERE o.courier_id = 1  -- ID курьера
GROUP BY o.id, o.order_number, o.recipient_name, o.order_status,
         o.delivery_cost, o.urgency_level, o.created_at, c.id, c.rating
ORDER BY datetime(o.created_at) DESC;

-- ЗАПРОС 2: Маршруты с максимальной загруженностью
-- 3НФ: total_distance_km удален, можно вычислить через координаты (здесь упрощенно - не вычисляем)
-- 3НФ: total_weight_kg вычисляется через JOIN order_items + products
SELECT 
    r.id,
    r.courier_id,
    u.username AS courier_name,
    r.route_date,
    COUNT(DISTINCT rs.id) AS total_stops,
    COALESCE(SUM(p.weight_kg * oi.quantity), 0) AS total_weight_kg,
    SUM(o.delivery_cost) AS total_route_revenue,
    AVG(p.weight_kg * oi.quantity) AS avg_order_weight,
    v.capacity_kg,
    ROUND(100.0 * COALESCE(SUM(p.weight_kg * oi.quantity), 0) / NULLIF(v.capacity_kg, 0), 2) AS vehicle_load_percentage
FROM routes r
LEFT JOIN route_stops rs ON r.id = rs.route_id
LEFT JOIN orders o ON rs.order_id = o.id
LEFT JOIN order_items oi ON o.id = oi.order_id
LEFT JOIN products p ON oi.product_id = p.id
LEFT JOIN couriers c ON r.courier_id = c.id
LEFT JOIN users u ON c.user_id = u.id
LEFT JOIN vehicles v ON c.vehicle_id = v.id
GROUP BY r.id, r.courier_id, u.username, r.route_date, v.capacity_kg
ORDER BY vehicle_load_percentage DESC;

-- ЗАПРОС 3: Расчет стоимости доставки (вес + тарифы)
-- 3НФ: total_weight_kg вычисляется через JOIN с order_items и products
-- ИСПРАВЛЕНО: используем подзапрос для delivery_pricing чтобы избежать дублирования
SELECT 
    o.order_number,
    o.recipient_name,
    o.delivery_city,
    SUM(oi.quantity) AS total_items,
    COALESCE(SUM(p.weight_kg * oi.quantity), 0) AS total_weight_kg,
    o.urgency_level,
    (SELECT base_price FROM delivery_pricing dp 
     WHERE dp.warehouse_id = o.sender_warehouse_id 
     AND dp.destination_city = o.delivery_city LIMIT 1) AS base_price,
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
WHERE datetime(o.created_at) >= datetime('now', '-7 days')
GROUP BY o.id, o.order_number, o.recipient_name, o.delivery_city, o.urgency_level, o.delivery_cost, o.sender_warehouse_id
ORDER BY datetime(o.created_at) DESC;

-- ЗАПРОС 4: Анализ производительности курьеров
-- 3НФ: total_deliveries вычисляется динамически через подзапрос
SELECT 
    u.username,
    c.id AS courier_id,
    c.status,
    c.rating,
    (SELECT COUNT(*) FROM orders o WHERE o.courier_id = c.id AND o.order_status = 'delivered') AS total_deliveries,
    (SELECT COUNT(*) FROM orders o WHERE o.courier_id = c.id AND o.order_status = 'delivered') AS completed_orders,
    (SELECT COUNT(*) FROM orders o WHERE o.courier_id = c.id AND o.order_status = 'pending') AS pending_orders,
    (SELECT AVG(o.delivery_cost) FROM orders o WHERE o.courier_id = c.id) AS avg_delivery_value,
    (SELECT SUM(o.delivery_cost) FROM orders o WHERE o.courier_id = c.id AND datetime(o.created_at) >= datetime('now', '-7 days')) AS revenue_week,
    (SELECT COUNT(*) FROM routes r WHERE r.courier_id = c.id AND date(r.route_date) = date('now')) AS routes_today,
    v.vehicle_type,
    v.license_plate,
    (SELECT COUNT(*) FROM tracking_events te WHERE te.order_id IN (SELECT o.id FROM orders o WHERE o.courier_id = c.id) AND datetime(te.event_timestamp) >= datetime('now', '-1 hour')) AS recent_activity
FROM couriers c
LEFT JOIN users u ON c.user_id = u.id
LEFT JOIN vehicles v ON c.vehicle_id = v.id
ORDER BY c.rating DESC, total_deliveries DESC;

-- ЗАПРОС 5: История доставок с полным отслеживанием
SELECT 
    o.order_number,
    o.recipient_name,
    te.event_type,
    te.event_timestamp,
    te.coordinates,
    te.notes,
    u.username AS courier_name,
    o.order_status,
    o.delivery_cost,
    LAG(te.event_timestamp) OVER (PARTITION BY o.id ORDER BY datetime(te.event_timestamp)) AS prev_event_time,
    CAST((julianday(te.event_timestamp) - julianday(LAG(te.event_timestamp) OVER (PARTITION BY o.id ORDER BY datetime(te.event_timestamp)))) * 24 * 60 AS INTEGER) AS minutes_since_last_event
FROM tracking_events te
LEFT JOIN orders o ON te.order_id = o.id
LEFT JOIN couriers c ON o.courier_id = c.id
LEFT JOIN users u ON c.user_id = u.id
WHERE datetime(o.created_at) >= datetime('now', '-7 days')
ORDER BY o.id, datetime(te.event_timestamp);
