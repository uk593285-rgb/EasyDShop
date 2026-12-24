import os
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy import create_engine, inspect, text
HERE = Path(__file__).parent
_engine = None

def backend():
    return "PostgreSQL" if os.getenv("DATABASE_URL") else "SQLite"

def engine():
    global _engine
    if _engine is None:
        url = os.getenv("DATABASE_URL") or f"sqlite:///{HERE.parent/'easydshop.db'}"
        url = url.replace("postgres://", "postgresql://", 1).replace("postgresql://", "postgresql+psycopg://", 1)
        e = create_engine(url, pool_pre_ping=True)
        if not inspect(e).has_table("products"):
            schema = "schema_postgres.sql" if backend() == "PostgreSQL" else "schema_sqlite.sql"
            with e.begin() as c:
                for f in (schema, "seed_mansehra.sql"):
                    for s in (HERE/f).read_text(encoding="utf-8").split(";\n"):
                        if s.strip(): c.exec_driver_sql(s.strip().rstrip(";") if not s.lstrip().startswith("CREATE TRIGGER ev_d") else s)
        _engine = e
    return _engine

def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")

def q(sql, **p):
    with engine().connect() as c:
        return [dict(r) for r in c.execute(text(sql), p).mappings()]

def run(sql, **p):
    with engine().begin() as c:
        return c.execute(text(sql), p).rowcount

def event(c, oid, ev):
    c.execute(text("INSERT INTO order_events(order_id,at,event) VALUES(:o,:a,:e)"), {"o":oid,"a":now(),"e":ev})

def place_order(customer, lat, lon, cart):
    with engine().begin() as c:
        total, items = 0, []
        for pid, n in cart.items():
            r = c.execute(text("UPDATE products SET stock=stock-:n WHERE id=:i AND stock>=:n AND expiry>=:d RETURNING name,price"),
                          {"n":n,"i":pid,"d":datetime.now().date().isoformat()}).first()
            if not r: raise ValueError("An item is out of stock or expired.")
            total += r.price*n
            items.append(f"{pid}:{n}")
        oid = c.execute(text("INSERT INTO orders(created,customer,lat,lon,items,total,status) VALUES(:a,:c,:la,:lo,:i,:t,'PLACED') RETURNING id"),
            {"a":now(),"c":customer,"la":lat,"lo":lon,"i":",".join(items),"t":total}).scalar_one()
        event(c, oid, "PLACED (simulated COD)")
        return oid

NEXT = {"PLACED":["PACKED","CANCELLED"], "PACKED":["OUT_FOR_DELIVERY","CANCELLED"], "OUT_FOR_DELIVERY":["DELIVERED"]}

def set_status(oid, new, rider):
    with engine().begin() as c:
        o = c.execute(text("SELECT * FROM orders WHERE id=:i"), {"i":oid}).mappings().one()
        if new not in NEXT.get(o["status"], []): raise ValueError("Invalid status change")
        if new in ("OUT_FOR_DELIVERY","DELIVERED") and not (rider or o["rider"]): raise ValueError("Assign a rider")
        changed = c.execute(text("UPDATE orders SET status=:s, rider=:r WHERE id=:i AND status=:old"),
                  {"s":new,"r":rider or o["rider"],"i":oid,"old":o["status"]}).rowcount
        if not changed: raise ValueError("Order changed; refresh")
        if new == "CANCELLED":
            for part in o["items"].split(","):
                pid, n = map(int, part.split(":"))
                c.execute(text("UPDATE products SET stock=stock+:n WHERE id=:i"), {"n":n,"i":pid})
        if new == "DELIVERED":
            c.execute(text("INSERT INTO loyalty_ledger(customer,order_id,points,at) VALUES(:c,:o,:p,:a)"),
                      {"c":o["customer"],"o":oid,"p":int(o["total"]//100),"a":now()})
        event(c, oid, new)

def settle(rider, handed):
    with engine().begin() as c:
        rows = c.execute(text("UPDATE orders SET settled=1 WHERE rider=:r AND status='DELIVERED' AND settled=0 RETURNING total"), {"r":rider}).all()
        expected = sum(r.total for r in rows)
        c.execute(text("INSERT INTO rider_cash_sessions(rider,expected,handed,at) VALUES(:r,:e,:h,:a)"), {"r":rider,"e":expected,"h":handed,"a":now()})
        return handed-expected
