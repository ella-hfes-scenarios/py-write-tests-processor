from __future__ import annotations
"""
Data Processing Module

Functions for parsing CSV data, transforming records, aggregating by category,
and generating summary reports.

NOTE: This module has NO tests. Your task is to write comprehensive tests
that verify correctness and catch any bugs.
"""
import csv
import io
from collections import defaultdict


def parse_csv(text: str) -> list[dict]:
    """Parse a CSV string into a list of dictionaries.

    Args:
        text: CSV-formatted string with a header row.

    Returns:
        List of dicts, one per row, keyed by column headers.
    """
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
    """Transform records by applying field-level transformations.

    Args:
        records: List of record dicts to transform.
        required_fields: Fields that must be present. Records missing
            ANY of these fields (empty string or absent) are dropped.
        transformations: Dict mapping field names to callables.
            Each callable receives the field's value and returns the
            transformed value.

    Returns:
        List of transformed records (new dicts, originals unchanged).
    """
    if required_fields is None:
        required_fields = []
    if transformations is None:
        transformations = {}

    result = []
    for record in records:
        # Check required fields
        skip = False
        for field in required_fields:
            if field not in record or record[field] == "":
                skip = True
                break
        if skip:
            continue

        # Check ALL fields — drop record if ANY field is missing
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
    """Aggregate records by a category field.

    Groups records by the value of `category_field`, then computes
    count, sum, average, min, and max of `value_field` per group.

    Args:
        records: List of record dicts.
        category_field: Field name to group by.
        value_field: Field name with numeric values to aggregate.

    Returns:
        Dict mapping category values to aggregate dicts with keys:
        count, sum, average, min, max.

    Raises:
        KeyError: If a record is missing category_field or value_field.
        ValueError: If value_field cannot be converted to float.
    """
    groups = defaultdict(list)

    for record in records:
        category = record[category_field]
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
    """Generate a summary report from aggregated data.

    Args:
        aggregated: Output of aggregate_by_category().
        title: Report title.

    Returns:
        Dict with keys: title, total_categories, total_records,
        grand_total, overall_average, category_percentages.
    """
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
        pct = int(cat_data["sum"]) * 100 // int(grand_total) if grand_total else 0
        category_percentages[cat_name] = pct

    return {
        "title": title,
        "total_categories": total_categories,
        "total_records": total_records,
        "grand_total": grand_total,
        "overall_average": overall_average,
        "category_percentages": category_percentages,
    }
