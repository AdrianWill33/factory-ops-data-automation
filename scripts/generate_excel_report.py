from __future__ import annotations

import html
import zipfile
from pathlib import Path
from xml.etree import ElementTree

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT_DIR / "data" / "raw"
OUTPUT_DIR = ROOT_DIR / "data" / "output"
KNOWLEDGE_PATH = ROOT_DIR / "knowledge" / "factory_kpi_knowledge.csv"
REPORT_PATH = OUTPUT_DIR / "factory_ops_report.xlsx"


def read_csv(name: str, parse_dates: list[str] | None = None) -> pd.DataFrame:
    path = RAW_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"Missing {path}. Run scripts/generate_sample_data.py first.")
    return pd.read_csv(path, parse_dates=parse_dates)


def validate_non_negative(frame: pd.DataFrame, columns: list[str], dataset_name: str) -> None:
    for column in columns:
        if (frame[column] < 0).any():
            raise ValueError(f"{dataset_name}.{column} contains negative values.")


def build_report_tables() -> dict[str, pd.DataFrame]:
    production = read_csv(
        "production_orders.csv",
        ["planned_start_date", "planned_finish_date", "actual_finish_date"],
    )
    inventory = read_csv("inventory_records.csv", ["updated_at"])
    consumption = read_csv("material_consumption.csv")
    shipments = read_csv("shipment_orders.csv", ["planned_ship_date", "actual_ship_date"])
    quality = read_csv("quality_records.csv")

    validate_non_negative(production, ["planned_qty", "actual_qty"], "production_orders")
    validate_non_negative(inventory, ["current_stock", "safety_stock"], "inventory_records")
    validate_non_negative(consumption, ["planned_usage", "actual_usage"], "material_consumption")
    validate_non_negative(shipments, ["shipment_qty"], "shipment_orders")
    validate_non_negative(quality, ["inspection_qty", "defect_qty"], "quality_records")

    production["achievement_rate"] = production["actual_qty"] / production["planned_qty"]
    production["is_delayed"] = production["actual_finish_date"] > production["planned_finish_date"]

    quality["yield_rate"] = 1 - quality["defect_qty"] / quality["inspection_qty"]
    production_quality = production.merge(quality, on=["order_id", "product_id"], how="left")

    inventory["stock_gap"] = inventory["current_stock"] - inventory["safety_stock"]
    inventory["risk_level"] = inventory["stock_gap"].apply(lambda value: "HIGH" if value < 0 else "NORMAL")
    inventory_warning = inventory.loc[inventory["current_stock"] < inventory["safety_stock"]].copy()

    production_exceptions = production_quality.loc[
        (production_quality["is_delayed"])
        | (production_quality["achievement_rate"] < 0.95)
        | (production_quality["yield_rate"] < 0.97)
    ].copy()

    consumption["overuse_qty"] = consumption["actual_usage"] - consumption["planned_usage"]
    consumption["overuse_rate"] = consumption["actual_usage"] / consumption["planned_usage"] - 1
    material_overuse = consumption.loc[consumption["overuse_qty"] > 0].copy()

    shipments["delay_days"] = (shipments["actual_ship_date"] - shipments["planned_ship_date"]).dt.days
    shipment_delay = shipments.loc[shipments["delay_days"] > 0].copy()

    daily_summary = (
        production.assign(production_date=production["actual_finish_date"].dt.date)
        .groupby("production_date", as_index=False)
        .agg(
            total_planned_qty=("planned_qty", "sum"),
            total_actual_qty=("actual_qty", "sum"),
            delayed_orders=("is_delayed", "sum"),
            order_count=("order_id", "count"),
        )
    )
    daily_summary["daily_achievement_rate"] = (
        daily_summary["total_actual_qty"] / daily_summary["total_planned_qty"]
    )

    dashboard = pd.DataFrame(
        [
            {"metric": "Total production orders", "value": len(production)},
            {"metric": "Delayed production orders", "value": int(production["is_delayed"].sum())},
            {"metric": "Inventory warning items", "value": len(inventory_warning)},
            {"metric": "Material overuse records", "value": len(material_overuse)},
            {"metric": "Delayed shipment orders", "value": len(shipment_delay)},
            {"metric": "Average achievement rate", "value": round(production["achievement_rate"].mean(), 4)},
            {"metric": "Average yield rate", "value": round(quality["yield_rate"].mean(), 4)},
        ]
    )

    kpi_knowledge = pd.read_csv(KNOWLEDGE_PATH)

    return {
        "dashboard": dashboard,
        "inventory_warning": inventory_warning,
        "production_exceptions": production_exceptions,
        "material_overuse": material_overuse,
        "shipment_delay": shipment_delay,
        "daily_summary": daily_summary,
        "kpi_knowledge": kpi_knowledge,
    }


def column_name(index: int) -> str:
    name = ""
    while index:
        index, remainder = divmod(index - 1, 26)
        name = chr(65 + remainder) + name
    return name


def value_to_cell(value: object, cell_ref: str, style_id: int) -> str:
    style_attr = f' s="{style_id}"' if style_id else ""

    if pd.isna(value):
        return f'<c r="{cell_ref}"{style_attr}/>'

    if isinstance(value, pd.Timestamp):
        text = value.strftime("%Y-%m-%d")
        return f'<c r="{cell_ref}" t="inlineStr"{style_attr}><is><t>{text}</t></is></c>'

    if hasattr(value, "isoformat") and value.__class__.__name__ in {"date", "datetime"}:
        text = value.isoformat()
        return f'<c r="{cell_ref}" t="inlineStr"{style_attr}><is><t>{text}</t></is></c>'

    if isinstance(value, bool):
        return f'<c r="{cell_ref}" t="b"{style_attr}><v>{int(value)}</v></c>'

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f'<c r="{cell_ref}"{style_attr}><v>{value}</v></c>'

    text = html.escape(str(value), quote=False)
    return f'<c r="{cell_ref}" t="inlineStr"{style_attr}><is><t>{text}</t></is></c>'


def worksheet_xml(sheet_name: str, frame: pd.DataFrame) -> str:
    warning_sheets = {"inventory_warning"}
    delay_sheets = {"production_exceptions", "shipment_delay", "material_overuse"}
    rows = []
    headers = list(frame.columns)
    max_widths = [len(str(column)) for column in headers]

    all_rows = [headers] + frame.astype(object).where(pd.notna(frame), "").values.tolist()
    for row_index, row_values in enumerate(all_rows, start=1):
        cells = []
        for column_index, value in enumerate(row_values, start=1):
            max_widths[column_index - 1] = max(max_widths[column_index - 1], len(str(value)))
            cell_ref = f"{column_name(column_index)}{row_index}"
            style_id = 1 if row_index == 1 else 0
            if row_index > 1 and sheet_name in warning_sheets:
                style_id = 2
            if row_index > 1 and sheet_name in delay_sheets:
                style_id = 3
            cells.append(value_to_cell(value, cell_ref, style_id))
        rows.append(f'<row r="{row_index}">{"".join(cells)}</row>')

    cols = []
    for index, width in enumerate(max_widths, start=1):
        cols.append(f'<col min="{index}" max="{index}" width="{min(width + 2, 35)}" customWidth="1"/>')

    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<cols>{"".join(cols)}</cols>'
        f'<sheetData>{"".join(rows)}</sheetData>'
        '</worksheet>'
    )


def workbook_xml(sheet_names: list[str]) -> str:
    sheets = []
    for index, sheet_name in enumerate(sheet_names, start=1):
        safe_name = html.escape(sheet_name[:31], quote=True)
        sheets.append(f'<sheet name="{safe_name}" sheetId="{index}" r:id="rId{index}"/>')
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<sheets>{"".join(sheets)}</sheets>'
        '</workbook>'
    )


def workbook_rels_xml(sheet_count: int) -> str:
    relationships = []
    for index in range(1, sheet_count + 1):
        relationships.append(
            f'<Relationship Id="rId{index}" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            f'Target="worksheets/sheet{index}.xml"/>'
        )
    relationships.append(
        f'<Relationship Id="rId{sheet_count + 1}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
    )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'{"".join(relationships)}'
        '</Relationships>'
    )


def root_rels_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        '</Relationships>'
    )


def content_types_xml(sheet_count: int) -> str:
    overrides = [
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
    ]
    for index in range(1, sheet_count + 1):
        overrides.append(
            f'<Override PartName="/xl/worksheets/sheet{index}.xml" '
            'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        f'{"".join(overrides)}'
        '</Types>'
    )


def styles_xml() -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<fonts count="2">'
        '<font><sz val="11"/><name val="Calibri"/></font>'
        '<font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Calibri"/></font>'
        '</fonts>'
        '<fills count="5">'
        '<fill><patternFill patternType="none"/></fill>'
        '<fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF1F4E78"/></patternFill></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FFFFC7CE"/></patternFill></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FFFFEB9C"/></patternFill></fill>'
        '</fills>'
        '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="4">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>'
        '<xf numFmtId="0" fontId="0" fillId="3" borderId="0" xfId="0" applyFill="1"/>'
        '<xf numFmtId="0" fontId="0" fillId="4" borderId="0" xfId="0" applyFill="1"/>'
        '</cellXfs>'
        '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
        '</styleSheet>'
    )


def validate_xml(xml_text: str) -> None:
    ElementTree.fromstring(xml_text.encode("utf-8"))


def write_xlsx(path: Path, tables: dict[str, pd.DataFrame]) -> None:
    sheet_names = list(tables.keys())
    xml_files = {
        "[Content_Types].xml": content_types_xml(len(sheet_names)),
        "_rels/.rels": root_rels_xml(),
        "xl/workbook.xml": workbook_xml(sheet_names),
        "xl/_rels/workbook.xml.rels": workbook_rels_xml(len(sheet_names)),
        "xl/styles.xml": styles_xml(),
    }

    for index, sheet_name in enumerate(sheet_names, start=1):
        xml_files[f"xl/worksheets/sheet{index}.xml"] = worksheet_xml(sheet_name, tables[sheet_name])

    for xml_text in xml_files.values():
        validate_xml(xml_text)

    with zipfile.ZipFile(path, mode="w", compression=zipfile.ZIP_DEFLATED) as workbook:
        for filename, xml_text in xml_files.items():
            workbook.writestr(filename, xml_text)


def main() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    tables = build_report_tables()
    write_xlsx(REPORT_PATH, tables)
    print(f"Generated report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
