import sqlite3
from typing import Dict, List, Optional
from src.config import DATA_DIR, DB_PATH, DEFAULT_RADIUS_KM

SAMPLE_PRODUCTS = [
    ("EDS-001", "Fresh Potatoes 1 kg", "آلو aloo alu potato", "Vegetables", 120, 45),
    ("EDS-002", "Red Onions 1 kg", "پیاز pyaz pyaaz onion", "Vegetables", 150, 38),
    ("EDS-003", "Super Basmati Rice 5 kg", "چاول chawal rice", "Staples", 1450, 22),
    ("EDS-004", "Chakki Atta 10 kg", "آٹا atta ata flour", "Staples", 1180, 30),
    ("EDS-005", "Daal Chana 1 kg", "دال daal dal lentils", "Pulses", 340, 40),
    ("EDS-006", "Cooking Oil Pouch 1 L", "تیل oil tel cooking oil", "Oil & Ghee", 560, 28),
    ("EDS-007", "Refined Sugar 1 kg", "چینی cheeni chini sugar", "Staples", 165, 50),
    ("EDS-008", "Fresh Milk 1 L", "دودھ doodh milk", "Dairy", 220, 18),
]


def get_conn() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS store_settings (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                store_lat REAL,
                store_lon REAL,
                radius_km REAL NOT NULL DEFAULT 50.0,
                ai_enabled INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        conn.execute(
            "INSERT OR IGNORE INTO store_settings (id, radius_km, ai_enabled) VALUES (1, ?, 1)",
            (DEFAULT_RADIUS_KM,),
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                sku TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                aliases TEXT DEFAULT '',
                category TEXT DEFAULT '',
                price_pkr REAL NOT NULL,
                stock_qty INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        count = conn.execute("SELECT COUNT(*) FROM products").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO products (sku, name, aliases, category, price_pkr, stock_qty) VALUES (?, ?, ?, ?, ?, ?)",
                SAMPLE_PRODUCTS,
            )


def get_store_settings() -> Dict:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM store_settings WHERE id = 1").fetchone()
        return dict(row) if row else {"store_lat": None, "store_lon": None, "radius_km": 50.0, "ai_enabled": 1}


def update_store_settings(lat: Optional[float], lon: Optional[float], radius_km: float, ai_enabled: bool) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE store_settings SET store_lat = ?, store_lon = ?, radius_km = ?, ai_enabled = ? WHERE id = 1",
            (lat, lon, radius_km, 1 if ai_enabled else 0),
        )


def list_products() -> List[Dict]:
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM products ORDER BY sku").fetchall()
        return [dict(r) for r in rows]
