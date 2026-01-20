-- Генерация больших объемов данных для тестирования
-- Требуется 100-200 записей в основных таблицах

-- Расширяем пользователей до 60
INSERT INTO users (username, email, role) VALUES
('user_007', 'user007@logistics.ru', 'manager'),
('user_008', 'user008@logistics.ru', 'courier'),
('user_009', 'user009@logistics.ru', 'courier'),
('user_010', 'user010@logistics.ru', 'courier'),
('user_011', 'user011@logistics.ru', 'courier'),
('user_012', 'user012@logistics.ru', 'courier'),
('user_013', 'user013@logistics.ru', 'courier'),
('user_014', 'user014@logistics.ru', 'courier'),
('user_015', 'user015@logistics.ru', 'courier'),
('user_016', 'user016@logistics.ru', 'courier'),
('user_017', 'user017@logistics.ru', 'courier'),
('user_018', 'user018@logistics.ru', 'courier'),
('user_019', 'user019@logistics.ru', 'dispatcher'),
('user_020', 'user020@logistics.ru', 'dispatcher'),
('user_021', 'user021@logistics.ru', 'manager'),
('user_022', 'user022@logistics.ru', 'manager'),
('user_023', 'user023@logistics.ru', 'manager'),
('user_024', 'user024@logistics.ru', 'courier'),
('user_025', 'user025@logistics.ru', 'courier'),
('user_026', 'user026@logistics.ru', 'courier'),
('user_027', 'user027@logistics.ru', 'courier'),
('user_028', 'user028@logistics.ru', 'courier'),
('user_029', 'user029@logistics.ru', 'courier'),
('user_030', 'user030@logistics.ru', 'courier'),
('user_031', 'user031@logistics.ru', 'courier'),
('user_032', 'user032@logistics.ru', 'courier'),
('user_033', 'user033@logistics.ru', 'courier'),
('user_034', 'user034@logistics.ru', 'courier'),
('user_035', 'user035@logistics.ru', 'courier'),
('user_036', 'user036@logistics.ru', 'courier'),
('user_037', 'user037@logistics.ru', 'courier'),
('user_038', 'user038@logistics.ru', 'courier'),
('user_039', 'user039@logistics.ru', 'courier'),
('user_040', 'user040@logistics.ru', 'courier'),
('user_041', 'user041@logistics.ru', 'courier'),
('user_042', 'user042@logistics.ru', 'courier'),
('user_043', 'user043@logistics.ru', 'courier'),
('user_044', 'user044@logistics.ru', 'courier'),
('user_045', 'user045@logistics.ru', 'courier'),
('user_046', 'user046@logistics.ru', 'courier'),
('user_047', 'user047@logistics.ru', 'courier'),
('user_048', 'user048@logistics.ru', 'courier'),
('user_049', 'user049@logistics.ru', 'courier'),
('user_050', 'user050@logistics.ru', 'courier'),
('user_051', 'user051@logistics.ru', 'dispatcher'),
('user_052', 'user052@logistics.ru', 'dispatcher'),
('user_053', 'user053@logistics.ru', 'dispatcher'),
('user_054', 'user054@logistics.ru', 'manager'),
('user_055', 'user055@logistics.ru', 'manager'),
('user_056', 'user056@logistics.ru', 'manager'),
('user_057', 'user057@logistics.ru', 'manager'),
('user_058', 'user058@logistics.ru', 'manager'),
('user_059', 'user059@logistics.ru', 'manager'),
('user_060', 'user060@logistics.ru', 'admin');

-- Расширяем товары до 50
INSERT INTO products (name, sku, category, weight_kg, volume_m3, price) VALUES
('Смартфон Samsung Galaxy S24', 'ELEC-001', 'Электроника', 0.18, 0.0002, 65000),
('Наушники Sony WH-1000XM5', 'ELEC-002', 'Электроника', 0.25, 0.003, 28000),
('Умные часы Apple Watch S9', 'ELEC-003', 'Электроника', 0.05, 0.0001, 45000),
('Планшет iPad Pro 12.9', 'ELEC-004', 'Электроника', 0.68, 0.005, 95000),
('Клавиатура Logitech MX Keys', 'ELEC-005', 'Электроника', 1.1, 0.006, 12000),
('Мышь Logitech MX Master 3S', 'ELEC-006', 'Электроника', 0.14, 0.001, 8500),
('Монитор Dell 27" 4K', 'ELEC-007', 'Электроника', 5.8, 0.05, 35000),
('Веб-камера Logitech C920', 'ELEC-008', 'Электроника', 0.16, 0.002, 7500),
('SSD Samsung 1TB', 'ELEC-009', 'Электроника', 0.05, 0.0001, 8900),
('Внешний HDD WD 2TB', 'ELEC-010', 'Электроника', 0.23, 0.001, 6800),
('Роутер TP-Link AX6000', 'ELEC-011', 'Электроника', 0.68, 0.004, 14000),
('Умная колонка Яндекс Станция', 'ELEC-012', 'Электроника', 1.4, 0.005, 9500),
('Фитнес-браслет Xiaomi Band 8', 'ELEC-013', 'Электроника', 0.03, 0.0001, 3500),
('Электробритва Philips', 'HOME-001', 'Бытовая техника', 0.28, 0.002, 7800),
('Фен Dyson Supersonic', 'HOME-002', 'Бытовая техника', 0.66, 0.003, 35000),
('Утюг Philips с паром', 'HOME-003', 'Бытовая техника', 1.5, 0.008, 4500),
('Электрочайник Bosch 1.7л', 'HOME-004', 'Бытовая техника', 1.2, 0.004, 3800),
('Кофеварка DeLonghi', 'HOME-005', 'Бытовая техника', 4.2, 0.015, 22000),
('Блендер Braun', 'HOME-006', 'Бытовая техника', 0.82, 0.003, 5600),
('Мультиварка Redmond 5л', 'HOME-007', 'Бытовая техника', 3.8, 0.012, 6900),
('Пылесос робот iRobot', 'HOME-008', 'Бытовая техника', 3.4, 0.01, 38000),
('Увлажнитель Xiaomi', 'HOME-009', 'Бытовая техника', 1.3, 0.006, 4200),
('Книга "Мастер и Маргарита"', 'BOOK-001', 'Книги', 0.5, 0.001, 850),
('Книга "Война и мир"', 'BOOK-002', 'Книги', 0.8, 0.002, 1200),
('Набор посуды 12 предметов', 'KITCH-001', 'Посуда', 4.5, 0.025, 8500),
('Термос Stanley 1л', 'KITCH-002', 'Посуда', 0.6, 0.002, 3200),
('Набор ножей 6шт', 'KITCH-003', 'Посуда', 1.2, 0.005, 4800),
('Доска разделочная бамбук', 'KITCH-004', 'Посуда', 0.9, 0.003, 1500),
('Сковорода антипригарная 28см', 'KITCH-005', 'Посуда', 1.1, 0.006, 2800),
('Кастрюля эмалированная 5л', 'KITCH-006', 'Посуда', 2.2, 0.008, 3200),
('Спортивная сумка Adidas', 'SPORT-001', 'Спорт', 0.4, 0.015, 3500),
('Коврик для йоги', 'SPORT-002', 'Спорт', 1.2, 0.008, 1800),
('Гантели 2x3кг', 'SPORT-003', 'Спорт', 6.2, 0.004, 2400),
('Скакалка профессиональная', 'SPORT-004', 'Спорт', 0.2, 0.001, 900),
('Рюкзак туристический 60л', 'SPORT-005', 'Спорт', 1.8, 0.06, 7500),
('Палатка 3-местная', 'SPORT-006', 'Спорт', 4.5, 0.03, 12000),
('Спальный мешок -10C', 'SPORT-007', 'Спорт', 2.1, 0.012, 4500),
('Игрушка конструктор LEGO', 'TOY-001', 'Игрушки', 0.8, 0.006, 5500),
('Настольная игра Монополия', 'TOY-002', 'Игрушки', 1.2, 0.008, 2800),
('Кукла Barbie', 'TOY-003', 'Игрушки', 0.3, 0.003, 2100),
('Машинка на радиоуправлении', 'TOY-004', 'Игрушки', 0.9, 0.007, 4200),
('Пазл 1000 элементов', 'TOY-005', 'Игрушки', 0.7, 0.004, 980),
('Парфюм Chanel 100мл', 'BEAUTY-001', 'Косметика', 0.2, 0.0005, 8500),
('Крем для лица Nivea', 'BEAUTY-002', 'Косметика', 0.15, 0.0003, 650),
('Помада MAC', 'BEAUTY-003', 'Косметика', 0.05, 0.0001, 2100);

-- Расширяем курьеров до 35
INSERT INTO couriers (user_id, vehicle_id, status, rating) VALUES
(8, 1, 'available', 4.6),
(9, 2, 'available', 4.8),
(10, 3, 'available', 4.5),
(11, 4, 'busy', 4.7),
(12, 1, 'available', 4.4),
(13, 2, 'available', 4.9),
(14, 3, 'busy', 4.3),
(15, 4, 'available', 4.6),
(16, 1, 'available', 4.8),
(17, 2, 'available', 4.5),
(18, 3, 'busy', 4.7),
(24, 4, 'available', 4.2),
(25, 1, 'available', 4.9),
(26, 2, 'available', 4.4),
(27, 3, 'available', 4.6),
(28, 4, 'busy', 4.5),
(29, 1, 'available', 4.8),
(30, 2, 'available', 4.3),
(31, 3, 'available', 4.7),
(32, 4, 'available', 4.6),
(33, 1, 'busy', 4.4),
(34, 2, 'available', 4.9),
(35, 3, 'available', 4.5),
(36, 4, 'available', 4.7),
(37, 1, 'available', 4.8),
(38, 2, 'busy', 4.6),
(39, 3, 'available', 4.4),
(40, 4, 'available', 4.9),
(41, 1, 'available', 4.5),
(42, 2, 'available', 4.7),
(43, 3, 'busy', 4.6),
(44, 4, 'available', 4.8);

-- Генерируем 150 заказов
-- Заказы 11-100
WITH RECURSIVE generate_orders(n) AS (
    SELECT 11
    UNION ALL
    SELECT n + 1 FROM generate_orders WHERE n < 100
)
INSERT INTO orders (order_number, sender_warehouse_id, delivery_address, delivery_city, delivery_coordinates,
                    recipient_name, recipient_phone, urgency_level, order_status, delivery_cost, payment_status, courier_id)
SELECT 
    'ORD-2026-' || SUBSTR('000' || n, -3, 3),
    1 + (n % 3),
    'ул. Тестовая, д. ' || n || ', кв. ' || (n % 150),
    CASE (n % 6)
        WHEN 0 THEN 'Москва'
        WHEN 1 THEN 'Санкт-Петербург'
        WHEN 2 THEN 'Казань'
        WHEN 3 THEN 'Новосибирск'
        WHEN 4 THEN 'Екатеринбург'
        ELSE 'Нижний Новгород'
    END,
    CAST((55.0 + (n % 10) / 10.0) AS TEXT) || ',' || CAST((37.0 + (n % 10) / 10.0) AS TEXT),
    'Получатель ' || n,
    '+7916' || SUBSTR('0000000' || (1234567 + n), -7, 7),
    CASE (n % 4)
        WHEN 0 THEN 'low'
        WHEN 1 THEN 'normal'
        WHEN 2 THEN 'high'
        ELSE 'urgent'
    END,
    CASE (n % 6)
        WHEN 0 THEN 'pending'
        WHEN 1 THEN 'confirmed'
        WHEN 2 THEN 'picked_up'
        WHEN 3 THEN 'in_transit'
        WHEN 4 THEN 'delivered'
        ELSE 'cancelled'
    END,
    250.0 + (n * 13.7),
    CASE (n % 3)
        WHEN 0 THEN 'pending'
        WHEN 1 THEN 'paid'
        ELSE 'paid'
    END,
    CASE WHEN (n % 4) = 0 THEN NULL ELSE 4 + (n % 32) END
FROM generate_orders;

-- Заказы 101-160
WITH RECURSIVE generate_orders(n) AS (
    SELECT 101
    UNION ALL
    SELECT n + 1 FROM generate_orders WHERE n < 160
)
INSERT INTO orders (order_number, sender_warehouse_id, delivery_address, delivery_city, delivery_coordinates,
                    recipient_name, recipient_phone, urgency_level, order_status, delivery_cost, payment_status, courier_id)
SELECT 
    'ORD-2026-' || SUBSTR('000' || n, -3, 3),
    1 + (n % 3),
    'пр. Новый, д. ' || n,
    CASE (n % 6)
        WHEN 0 THEN 'Москва'
        WHEN 1 THEN 'Санкт-Петербург'
        WHEN 2 THEN 'Казань'
        WHEN 3 THEN 'Новосибирск'
        WHEN 4 THEN 'Екатеринбург'
        ELSE 'Краснодар'
    END,
    CAST((55.0 + (n % 10) / 10.0) AS TEXT) || ',' || CAST((37.0 + (n % 10) / 10.0) AS TEXT),
    'Клиент ' || n,
    '+7916' || SUBSTR('0000000' || (2000000 + n), -7, 7),
    CASE (n % 4)
        WHEN 0 THEN 'low'
        WHEN 1 THEN 'normal'
        WHEN 2 THEN 'high'
        ELSE 'urgent'
    END,
    CASE (n % 5)
        WHEN 0 THEN 'pending'
        WHEN 1 THEN 'confirmed'
        WHEN 2 THEN 'in_transit'
        WHEN 3 THEN 'delivered'
        ELSE 'picked_up'
    END,
    200.0 + (n * 17.3),
    CASE (n % 3)
        WHEN 0 THEN 'pending'
        WHEN 1 THEN 'paid'
        ELSE 'paid'
    END,
    4 + (n % 32)
FROM generate_orders;

-- Генерируем order_items (250+ позиций)
WITH RECURSIVE generate_items(n) AS (
    SELECT 12
    UNION ALL
    SELECT n + 1 FROM generate_items WHERE n < 280
)
INSERT INTO order_items (order_id, product_id, quantity, unit_price)
SELECT 
    11 + ((n - 12) / 2),
    9 + (n % 45),
    1 + (n % 3),
    1500.0 + (n * 234) % 8000
FROM generate_items;

-- Генерируем маршруты (40 маршрутов)
WITH RECURSIVE generate_routes(n) AS (
    SELECT 5
    UNION ALL
    SELECT n + 1 FROM generate_routes WHERE n < 44
)
INSERT INTO routes (courier_id, route_date, route_status, estimated_duration_hours)
SELECT 
    4 + (n % 32),
    DATE('2026-01-' || SUBSTR('00' || (5 + (n % 25)), -2, 2)),
    CASE (n % 4)
        WHEN 0 THEN 'planned'
        WHEN 1 THEN 'in_progress'
        WHEN 2 THEN 'completed'
        ELSE 'completed'
    END,
    4.0 + (n % 8) * 0.5
FROM generate_routes;

-- Генерируем route_stops (150+ остановок)
WITH RECURSIVE generate_stops(n) AS (
    SELECT 8
    UNION ALL
    SELECT n + 1 FROM generate_stops WHERE n < 170
)
INSERT INTO route_stops (route_id, order_id, stop_sequence, estimated_arrival, actual_arrival)
SELECT 
    5 + (n % 40),
    11 + (n % 150),
    1 + ((n / 40) % 5),
    '2026-01-15 ' || SUBSTR('00' || (8 + (n % 10)), -2, 2) || ':' || SUBSTR('00' || (n % 60), -2, 2) || ':00',
    CASE WHEN (n % 3) = 0 THEN '2026-01-15 ' || SUBSTR('00' || (8 + (n % 10)), -2, 2) || ':' || SUBSTR('00' || (15 + (n % 45)), -2, 2) || ':00' ELSE NULL END
FROM generate_stops;

-- Генерируем tracking_events (400+ событий)
WITH RECURSIVE generate_events(n) AS (
    SELECT 12
    UNION ALL
    SELECT n + 1 FROM generate_events WHERE n < 450
)
INSERT INTO tracking_events (order_id, event_type, event_timestamp, coordinates, notes)
SELECT 
    11 + (n % 150),
    CASE ((n / 150) % 5)
        WHEN 0 THEN 'created'
        WHEN 1 THEN 'confirmed'
        WHEN 2 THEN 'picked_up'
        WHEN 3 THEN 'in_transit'
        ELSE 'delivered'
    END,
    DATETIME('2026-01-10 08:00:00', '+' || (n * 15) || ' minutes'),
    CAST((55.0 + (n % 100) / 10.0) AS TEXT) || ',' || CAST((37.0 + (n % 100) / 10.0) AS TEXT),
    'Автоматическое событие #' || n
FROM generate_events;

-- Генерируем тарифы доставки (25 тарифов)
WITH RECURSIVE generate_pricing(n) AS (
    SELECT 5
    UNION ALL
    SELECT n + 1 FROM generate_pricing WHERE n < 29
)
INSERT INTO delivery_pricing (warehouse_id, destination_city, base_price, price_per_kg, price_per_m3, price_per_km, urgency_multiplier)
SELECT 
    1 + (n % 3),
    CASE (n % 6)
        WHEN 0 THEN 'Москва'
        WHEN 1 THEN 'Санкт-Петербург'
        WHEN 2 THEN 'Казань'
        WHEN 3 THEN 'Новосибирск'
        WHEN 4 THEN 'Екатеринбург'
        ELSE 'Краснодар'
    END,
    150.0 + (n * 25) % 200,
    15.0 + (n * 3) % 30,
    1000.0 + (n * 50) % 500,
    5.0 + (n % 10),
    1.0 + (n % 3) * 0.5
FROM generate_pricing;

-- Генерируем inventory (100+ записей)
WITH RECURSIVE generate_inventory(n) AS (
    SELECT 1
    UNION ALL
    SELECT n + 1 FROM generate_inventory WHERE n < 120
)
INSERT INTO inventory (warehouse_id, product_id, quantity)
SELECT 
    1 + (n % 3),
    9 + (n % 45),
    10 + (n * 7) % 200
FROM generate_inventory;
