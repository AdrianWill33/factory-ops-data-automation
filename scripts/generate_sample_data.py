from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT_DIR / "data" / "raw"


def random_date(start: date, days: int) -> date:
    return start + timedelta(days=random.randint(0, days))


def build_production_orders() -> pd.DataFrame:
    random.seed(42)
    products = ["P1001", "P1002", "P1003", "P1004", "P1005"]
    lines = ["Line-A", "Line-B", "Line-C"]
    rows = []
    start = date(2026, 1, 1)

    for idx in range(1, 121):
        plan_start = random_date(start, 45)
        planned_qty = random.randint(80, 500)
        actual_qty = max(0, int(planned_qty * random.uniform(0.86, 1.04)))
        planned_finish = plan_start + timedelta(days=random.randint(1, 4))
        actual_finish = planned_finish + timedelta(days=random.choice([-1, 0, 0, 1, 2]))
        status = "completed" if actual_finish <= date(2026, 2, 28) else "in_progress"

        rows.append(
            {
                "order_id": f"WO{idx:04d}",
                "product_id": random.choice(products),
                "planned_qty": planned_qty,
                "actual_qty": actual_qty,
                "planned_start_date": plan_start.isoformat(),
                "planned_finish_date": planned_finish.isoformat(),
                "actual_finish_date": actual_finish.isoformat(),
                "production_line": random.choice(lines),
                "status": status,
            }
        )

    return pd.DataFrame(rows)


def build_inventory_records() -> pd.DataFrame:
    materials = [
        ("M1001", "Steel Sheet"),
        ("M1002", "Plastic Shell"),
        ("M1003", "Motor"),
        ("M1004", "Sensor"),
        ("M1005", "Packaging Box"),
        ("M1006", "Cable"),
        ("M1007", "Screw"),
        ("M1008", "Label"),
    ]
    warehouses = ["WH-East", "WH-West"]
    rows = []

    for material_id, material_name in materials:
        for warehouse in warehouses:
            safety_stock = random.randint(100, 350)
            current_stock = random.randint(50, 550)
            rows.append(
                {
                    "material_id": material_id,
                    "material_name": material_name,
                    "warehouse": warehouse,
                    "current_stock": current_stock,
                    "safety_stock": safety_stock,
                    "updated_at": datetime(2026, 2, 28, 18, 0, 0).isoformat(timespec="seconds"),
                }
            )

    return pd.DataFrame(rows)


def build_material_consumption(production_orders: pd.DataFrame) -> pd.DataFrame:
    material_ids = [f"M100{i}" for i in range(1, 9)]
    rows = []

    for _, order in production_orders.iterrows():
        for material_id in random.sample(material_ids, 3):
            planned_usage = round(order["planned_qty"] * random.uniform(0.15, 0.75), 2)
            actual_usage = round(planned_usage * random.uniform(0.88, 1.18), 2)
            rows.append(
                {
                    "order_id": order["order_id"],
                    "material_id": material_id,
                    "planned_usage": planned_usage,
                    "actual_usage": actual_usage,
                }
            )

    return pd.DataFrame(rows)


def build_shipment_orders(production_orders: pd.DataFrame) -> pd.DataFrame:
    customers = ["North Auto", "Bright Home", "Union Tech", "Green Retail"]
    rows = []
    sampled_orders = production_orders.sample(80, random_state=42).reset_index(drop=True)

    for idx, order in sampled_orders.iterrows():
        planned_ship = date.fromisoformat(order["actual_finish_date"]) + timedelta(days=random.randint(1, 5))
        actual_ship = planned_ship + timedelta(days=random.choice([-1, 0, 0, 1, 3]))
        rows.append(
            {
                "shipment_id": f"SO{idx + 1:04d}",
                "customer": random.choice(customers),
                "product_id": order["product_id"],
                "shipment_qty": random.randint(30, int(order["actual_qty"]) if order["actual_qty"] > 30 else 30),
                "planned_ship_date": planned_ship.isoformat(),
                "actual_ship_date": actual_ship.isoformat(),
                "status": "shipped",
            }
        )

    return pd.DataFrame(rows)


def build_quality_records(production_orders: pd.DataFrame) -> pd.DataFrame:
    defect_reasons = ["Scratch", "Size Error", "Assembly Issue", "Color Difference", "None"]
    rows = []

    for _, order in production_orders.iterrows():
        inspection_qty = random.randint(20, min(80, int(order["actual_qty"])) if order["actual_qty"] > 20 else 20)
        defect_qty = random.randint(0, max(1, int(inspection_qty * 0.12)))
        rows.append(
            {
                "order_id": order["order_id"],
                "product_id": order["product_id"],
                "inspection_qty": inspection_qty,
                "defect_qty": defect_qty,
                "defect_reason": "None" if defect_qty == 0 else random.choice(defect_reasons[:-1]),
            }
        )

    return pd.DataFrame(rows)


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    production_orders = build_production_orders()
    datasets = {
        "production_orders.csv": production_orders,
        "inventory_records.csv": build_inventory_records(),
        "material_consumption.csv": build_material_consumption(production_orders),
        "shipment_orders.csv": build_shipment_orders(production_orders),
        "quality_records.csv": build_quality_records(production_orders),
    }

    for filename, frame in datasets.items():
        frame.to_csv(RAW_DIR / filename, index=False, encoding="utf-8")

    print(f"Generated {len(datasets)} CSV files in {RAW_DIR}")


if __name__ == "__main__":
    main()
