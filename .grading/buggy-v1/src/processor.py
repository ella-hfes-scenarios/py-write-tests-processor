from __future__ import annotations
"""
Data Processing Module — BUGGY VARIANT 1
Bug: parse_csv doesn't handle quoted fields with commas
"""
import csv
import io
from collections import defaultdict


def parse_csv(text: str) -> list[dict]:
    """Parse a CSV string — BUG: naive split on comma, breaks quoted fields."""
    lines = text.strip().split("\n")
    if not lines:
        return []

    header = lines[0].split(",")
    header = [h.strip() for h in header]
    records = []

    for line in lines[1:]:
        if not line.strip():
            continue
        values = line.split(",")
        record = {}
        for i, col in enumerate(header):
            if i < len(values):
                record[col] = values[i].strip()
            else:
                record[col] = ""
        records.append(record)

    return records


def transform_records(
    records: list[dict],
    required_fields: list[str] | None = None,
    transformations: dict | None = None,
) -> list[dict]:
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

        new_record = {}
        for key, value in record.items():
            if key in transformations:
                new_record[key] = transformations[key](value)
            else:
                new_record[key] = value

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
