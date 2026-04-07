from __future__ import annotations
"""
Data Processing Module — BUGGY VARIANT 2
Bug: transform_records drops records with missing optional fields
"""
import csv
import io
from collections import defaultdict


def parse_csv(text: str) -> list[dict]:
    reader = csv.reader(io.StringIO(text.strip()))
    rows = list(reader)
    if not rows:
        return []

    header = [h.strip() for h in rows[0]]
    records = []

    for row in rows[1:]:
        if not any(cell.strip() for cell in row):
            continue
        record = {}
        for i, col in enumerate(header):
            if i < len(row):
                record[col] = row[i].strip()
            else:
                record[col] = ""
        records.append(record)

    return records


def transform_records(
    records: list[dict],
    required_fields: list[str] | None = None,
    transformations: dict | None = None,
) -> list[dict]:
    """BUG: Drops records if ANY field is empty, not just required fields."""
    if required_fields is None:
        required_fields = []
    if transformations is None:
        transformations = {}

    result = []
    for record in records:
        skip = False
        for field in required_fields:
            if field not in record or record[field] == "":
                skip = True
                break
        if skip:
            continue

        # BUG: checks ALL fields, drops if any optional field is empty
        new_record = {}
        all_present = True
        for key, value in record.items():
            if value == "":
                all_present = False
                break
            if key in transformations:
                new_record[key] = transformations[key](value)
            else:
                new_record[key] = value

        if not all_present:
            continue

        result.append(new_record)

    return result


def aggregate_by_category(
    records: list[dict],
    category_field: str,
    value_field: str,
) -> dict[str, dict]:
    groups = defaultdict(list)

    for record in records:
        category = record[category_field].strip()
        value = float(record[value_field])
        groups[category].append(value)

    result = {}
    for category, values in groups.items():
        result[category] = {
            "count": len(values),
            "sum": sum(values),
            "average": sum(values) / len(values),
            "min": min(values),
            "max": max(values),
        }

    return result


def generate_summary(
    aggregated: dict[str, dict],
    title: str = "Summary Report",
) -> dict:
    if not aggregated:
        return {
            "title": title,
            "total_categories": 0,
            "total_records": 0,
            "grand_total": 0,
            "overall_average": 0,
            "category_percentages": {},
        }

    total_categories = len(aggregated)
    total_records = sum(cat["count"] for cat in aggregated.values())
    grand_total = sum(cat["sum"] for cat in aggregated.values())
    overall_average = grand_total / total_records if total_records else 0

    category_percentages = {}
    for cat_name, cat_data in aggregated.items():
        pct = (cat_data["sum"] / grand_total * 100) if grand_total else 0
        category_percentages[cat_name] = round(pct, 2)

    return {
        "title": title,
        "total_categories": total_categories,
        "total_records": total_records,
        "grand_total": grand_total,
        "overall_average": overall_average,
        "category_percentages": category_percentages,
    }
