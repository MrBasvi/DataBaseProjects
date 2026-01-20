-- =====================================================
-- ЗАПОЛНЕНИЕ ТЕСТОВЫМИ ДАННЫМИ (SQLite)
-- Система логистики и управления доставками
-- =====================================================

-- 1. Вставка пользователей
INSERT INTO users (username, email, role) VALUES
('admin_user', 'admin@logistic.com', 'admin'),
('manager_ivan', 'ivan@logistic.com', 'manager'),
('dispatcher_maria', 'maria@logistic.com', 'dispatcher'),
('courier_alex', 'alex@logistic.com', 'courier'),
('courier_dmitry', 'dmitry@logistic.com', 'courier'),
('courier_anna', 'anna@logistic.com', 'courier');

-- 2. Вставка складов
INSERT INTO warehouses (name, address, city, coordinates, manager_id) VALUES
('Центральный склад', 'Пролетарская ул., 42', 'Москва', '55.7558,37.6173', 2),
('Склад Санкт-Петербург', 'Невский пр., 100', 'Санкт-Петербург', '59.9311,30.3609', 2),
('Склад Екатеринбург', 'Ленина ул., 50', 'Екатеринбург', '56.8389,60.6057', 2);

-- 3. Вставка товаров
INSERT INTO products (name, sku, category, weight_kg, volume_m3, price) VALUES
('Ноутбук Dell', 'DELL-001', 'Электроника', 2.5, 0.01, 45000),
('Монитор LG', 'LG-MON-27', 'Электроника', 6.0, 0.05, 25000),
('Клавиатура Logitech', 'LOG-KB-001', 'Аксессуары', 0.5, 0.002, 3500),
('Мышка Razer', 'RAZ-MS-001', 'Аксессуары', 0.1, 0.0005, 2500),
('Документы А4', 'PAP-A4-500', 'Канцелярия', 2.5, 0.003, 300),
('Картридж HP', 'HP-CART-001', 'Расходники', 0.2, 0.0005, 1500),
('Пакет посылки', 'BOX-STD-01', 'Упаковка', 0.5, 0.015, 150),
('Наклейка доставки', 'STICK-100', 'Расходники', 0.05, 0.0001, 50);

-- 4. Вставка наличия товара на складах
INSERT INTO inventory (warehouse_id, product_id, quantity) VALUES
(1, 1, 50),
(1, 2, 30),
(1, 3, 200),
(1, 4, 150),
(1, 5, 1000),
(2, 1, 30),
(2, 2, 20),
(2, 3, 150),
(3, 1, 25),
(3, 2, 15);

-- 5. Вставка транспортных средств
INSERT INTO vehicles (license_plate, vehicle_type, capacity_kg, capacity_m3, status) VALUES
('BIKE-001', 'bike', 30, 0.1, 'available'),
('BIKE-002', 'bike', 30, 0.1, 'available'),
('CAR-001', 'car', 500, 2.0, 'available'),
('TRUCK-001', 'truck', 2000, 8.0, 'available');

-- 6. Вставка курьеров
INSERT INTO couriers (user_id, vehicle_id, status, rating) VALUES
(4, 1, 'busy', 4.8),
(5, 2, 'available', 4.6),
(6, 3, 'busy', 4.5);

-- 7. Вставка заказов
INSERT INTO orders (order_number, sender_warehouse_id, delivery_address, delivery_city, delivery_coordinates, 
                    recipient_name, recipient_phone, urgency_level, order_status, 
                    delivery_cost, payment_status, courier_id) VALUES
('ORD-2026-001', 1, 'Тверская ул., 10, кв. 5', 'Москва', '55.7600,37.6100', 'Иван Петров', '+79991000001', 'normal', 'in_transit', 350, 'paid', 1),
('ORD-2026-002', 1, 'Кутузовский пр., 20', 'Москва', '55.7400,37.5900', 'Мария Сидорова', '+79991000002', 'high', 'in_transit', 450, 'paid', 1),
('ORD-2026-003', 1, 'Ленинский пр., 30', 'Москва', '55.7500,37.6200', 'Алексей Иванов', '+79991000003', 'normal', 'pending', 300, 'pending', NULL),
('ORD-2026-004', 1, 'Проспект Мира, 50', 'Москва', '55.7700,37.6000', 'Елена Кузнецова', '+79991000004', 'urgent', 'in_transit', 600, 'paid', 3),
('ORD-2026-005', 2, 'Невский пр., 100', 'Санкт-Петербург', '59.9311,30.3609', 'Петр Смирнов', '+79991000005', 'normal', 'pending', 700, 'pending', NULL),
('ORD-2026-006', 1, 'Пролетарская ул., 15', 'Москва', '55.7550,37.6180', 'Ольга Волкова', '+79991000006', 'low', 'delivered', 200, 'paid', 1),
('ORD-2026-007', 1, 'Красная площадь, 1', 'Москва', '55.7535,37.6208', 'Сергей Павлов', '+79991000007', 'normal', 'pending', 320, 'pending', NULL),
('ORD-2026-008', 3, 'Тельма ул., 42', 'Екатеринбург', '56.8389,60.6057', 'Наталья Лебедева', '+79991000008', 'high', 'pending', 1200, 'pending', NULL),
('ORD-2026-009', 1, 'Садовая ул., 25', 'Москва', '55.7480,37.6250', 'Константин Орлов', '+79991000009', 'normal', 'in_transit', 500, 'paid', 3),
('ORD-2026-010', 1, 'Вавилова ул., 55', 'Москва', '55.7350,37.6350', 'Дарья Казакова', '+79991000010', 'normal', 'delivered', 400, 'paid', 1);

-- 8. Вставка элементов заказа
INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES
(1, 1, 1, 45000),
(1, 3, 1, 3500),
(2, 2, 1, 25000),
(3, 4, 1, 2500),
(4, 1, 2, 45000),
(5, 5, 5, 300),
(6, 6, 10, 1500),
(7, 3, 2, 3500),
(8, 2, 3, 25000),
(9, 4, 5, 2500),
(10, 1, 1, 45000);

-- 9. Вставка маршрутов
INSERT INTO routes (courier_id, route_date, route_status, estimated_duration_hours) VALUES
(1, date('now'), 'in_progress', 8),
(1, date('now', '-1 day'), 'completed', 7),
(2, date('now'), 'planned', 5),
(3, date('now'), 'in_progress', 12);

-- 10. Вставка остановок маршрута
INSERT INTO route_stops (route_id, order_id, stop_sequence, estimated_arrival, actual_arrival) VALUES
(1, 1, 1, datetime('now', '+30 minutes'), datetime('now', '+25 minutes')),
(1, 2, 2, datetime('now', '+90 minutes'), datetime('now', '+85 minutes')),
(1, 9, 3, datetime('now', '+150 minutes'), NULL),
(1, 7, 4, datetime('now', '+200 minutes'), NULL),
(2, 6, 1, datetime('now', '-23 hours', '+30 minutes'), datetime('now', '-23 hours', '+25 minutes')),
(2, 10, 2, datetime('now', '-22 hours'), datetime('now', '-22 hours', '-5 minutes')),
(4, 4, 1, datetime('now', '+2 hours'), NULL),
(4, 8, 2, datetime('now', '+4 hours'), NULL);

-- 11. Вставка событий трекинга
INSERT INTO tracking_events (order_id, event_type, event_timestamp, coordinates, notes) VALUES
(1, 'created', datetime('now', '-2 hours'), '55.7558,37.6173', 'Заказ создан на центральном складе'),
(1, 'picked_up', datetime('now', '-90 minutes'), '55.7558,37.6173', 'Заказ собран и готов к отправке'),
(1, 'in_transit', datetime('now', '-60 minutes'), '55.7500,37.6200', 'Курьер забрал заказ, в пути к клиенту'),
(1, 'arrived', datetime('now', '-10 minutes'), '55.7450,37.6250', 'Курьер прибыл на место доставки'),
(2, 'created', datetime('now', '-3 hours'), '55.7558,37.6173', 'Срочный заказ создан'),
(2, 'picked_up', datetime('now', '-160 minutes'), '55.7558,37.6173', 'Срочный заказ собран'),
(2, 'in_transit', datetime('now', '-100 minutes'), '55.7520,37.6180', 'Срочный заказ в пути'),
(6, 'created', datetime('now', '-25 hours'), '55.7558,37.6173', 'Заказ создан'),
(6, 'delivered', datetime('now', '-4 hours'), '55.7400,37.6300', 'Заказ доставлен клиенту'),
(10, 'created', datetime('now', '-24 hours'), '55.7558,37.6173', 'Заказ создан'),
(10, 'delivered', datetime('now', '-5 hours'), '55.7350,37.6350', 'Заказ доставлен');

-- 12. Вставка тарифов доставки
INSERT INTO delivery_pricing (warehouse_id, destination_city, base_price, price_per_kg, price_per_m3, price_per_km, urgency_multiplier) VALUES
(1, 'Москва', 200, 10, 5000, 2, 1.0),
(1, 'Санкт-Петербург', 500, 15, 8000, 3, 1.2),
(1, 'Екатеринбург', 800, 20, 10000, 4, 1.5),
(2, 'Санкт-Петербург', 200, 10, 5000, 2, 1.0),
(1, 'Москва', 200, 10, 5000, 2, 1.5);
