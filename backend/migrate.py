import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from backend.database.db import engine
from sqlalchemy import text

NEW_COLUMNS = [
    ("contractor_research", "ALTER TABLE contractor_research ADD COLUMN sales_brief TEXT"),
    ("contractor_research", "ALTER TABLE contractor_research ADD COLUMN recommended_products TEXT"),
]

with engine.connect() as conn:
    for table, stmt in NEW_COLUMNS:
        try:
            conn.execute(text(stmt))
            conn.commit()
            col = stmt.split("ADD COLUMN ")[1].split(" ")[0]
            print(f"  Added to {table}: {col}")
        except Exception:
            col = stmt.split("ADD COLUMN ")[1].split(" ")[0]
            print(f"  Skip (exists): {table}.{col}")

print("Migration complete.")
