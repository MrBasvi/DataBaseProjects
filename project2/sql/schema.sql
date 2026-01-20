-- =====================================================
-- СИСТЕМА ЛОГИСТИКИ И УПРАВЛЕНИЯ ДОСТАВКАМИ
-- SQLite Schema
-- =====================================================

-- Таблица пользователей (администраторы, менеджеры)
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (role IN ('admin', 'manager', 'dispatcher', 'courier')),
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Таблица складов
CREATE TABLE IF NOT EXISTS warehouses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    address TEXT NOT NULL,
    city TEXT NOT NULL,
    coordinates TEXT,
    manager_id INTEGER,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (manager_id) REFERENCES users(id)
);

-- Таблица товаров
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    sku TEXT NOT NULL UNIQUE,
    category TEXT,
    weight_kg REAL NOT NULL,
    volume_m3 REAL NOT NULL,
    price REAL NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Таблица наличия товаров на складе
CREATE TABLE IF NOT EXISTS inventory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    warehouse_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 0,
    last_updated TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Таблица транспортных средств
CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    license_plate TEXT NOT NULL UNIQUE,
    vehicle_type TEXT NOT NULL CHECK (vehicle_type IN ('bike', 'car', 'truck')),
    capacity_kg REAL NOT NULL,
    capacity_m3 REAL NOT NULL,
    status TEXT DEFAULT 'available',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Таблица курьеров
CREATE TABLE IF NOT EXISTS couriers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    vehicle_id INTEGER,
    status TEXT DEFAULT 'available' CHECK (status IN ('available', 'busy', 'offline')),
    rating REAL DEFAULT 0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (vehicle_id) REFERENCES vehicles(id)
);

-- Таблица заказов
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_number TEXT NOT NULL UNIQUE,
    sender_warehouse_id INTEGER NOT NULL,
    delivery_address TEXT NOT NULL,
    delivery_city TEXT NOT NULL,
    delivery_coordinates TEXT,
    recipient_name TEXT NOT NULL,
    recipient_phone TEXT NOT NULL,
    urgency_level TEXT DEFAULT 'normal' CHECK (urgency_level IN ('low', 'normal', 'high', 'urgent')),
    order_status TEXT DEFAULT 'pending' CHECK (order_status IN ('pending', 'confirmed', 'picked_up', 'in_transit', 'delivered', 'cancelled')),
    delivery_cost REAL,
    payment_status TEXT DEFAULT 'pending' CHECK (payment_status IN ('pending', 'paid', 'refunded')),
    courier_id INTEGER,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_warehouse_id) REFERENCES warehouses(id),
    FOREIGN KEY (courier_id) REFERENCES couriers(id)
);

-- Таблица позиций в заказах
CREATE TABLE IF NOT EXISTS order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- Таблица маршрутов
CREATE TABLE IF NOT EXISTS routes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    courier_id INTEGER NOT NULL,
    route_date TEXT NOT NULL,
    route_status TEXT DEFAULT 'planned' CHECK (route_status IN ('planned', 'in_progress', 'completed', 'cancelled')),
    estimated_duration_hours REAL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (courier_id) REFERENCES couriers(id)
);

-- Таблица остановок маршрута
CREATE TABLE IF NOT EXISTS route_stops (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    route_id INTEGER NOT NULL,
    order_id INTEGER NOT NULL,
    stop_sequence INTEGER NOT NULL,
    estimated_arrival TEXT,
    actual_arrival TEXT,
    FOREIGN KEY (route_id) REFERENCES routes(id),
    FOREIGN KEY (order_id) REFERENCES orders(id)
);

-- Таблица событий трекинга
CREATE TABLE IF NOT EXISTS tracking_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    event_type TEXT NOT NULL CHECK (event_type IN ('created', 'confirmed', 'picked_up', 'in_transit', 'arrived', 'delivered', 'failed', 'cancelled')),
    event_timestamp TEXT DEFAULT CURRENT_TIMESTAMP,
    coordinates TEXT,
    notes TEXT,
    FOREIGN KEY (order_id) REFERENCES orders(id)
);

-- Таблица тарифов доставки
CREATE TABLE IF NOT EXISTS delivery_pricing (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    warehouse_id INTEGER NOT NULL,
    destination_city TEXT NOT NULL,
    base_price REAL NOT NULL,
    price_per_kg REAL NOT NULL,
    price_per_m3 REAL NOT NULL,
    price_per_km REAL NOT NULL,
    urgency_multiplier REAL DEFAULT 1.0,
    FOREIGN KEY (warehouse_id) REFERENCES warehouses(id)
);

-- Индексы для оптимизации
CREATE INDEX IF NOT EXISTS idx_orders_status ON orders(order_status);
CREATE INDEX IF NOT EXISTS idx_orders_courier ON orders(courier_id);
CREATE INDEX IF NOT EXISTS idx_orders_warehouse ON orders(sender_warehouse_id);
CREATE INDEX IF NOT EXISTS idx_tracking_order ON tracking_events(order_id);
CREATE INDEX IF NOT EXISTS idx_tracking_timestamp ON tracking_events(event_timestamp);
CREATE INDEX IF NOT EXISTS idx_inventory_warehouse ON inventory(warehouse_id);
CREATE INDEX IF NOT EXISTS idx_couriers_status ON couriers(status);
CREATE INDEX IF NOT EXISTS idx_routes_date ON routes(route_date);
