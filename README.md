# Test-Writing Challenge: Data Processor

## Problem

You have a data processing module (`src/processor.py`) with four functions but **no tests**. Your task is to write comprehensive tests that thoroughly verify the correctness of each function.

The module may contain bugs. Your tests should be good enough to catch them.

## The Module

### `parse_csv(text: str) -> list[dict]`
Parses a CSV-formatted string into a list of dictionaries. The first line is treated as headers.

### `transform_records(records, required_fields, transformations) -> list[dict]`
Applies field-level transformations to records. Records missing **required** fields are dropped. An optional `transformations` dict maps field names to callables.

### `aggregate_by_category(records, category_field, value_field) -> dict`
Groups records by a category field and computes count, sum, average, min, and max for a numeric value field.

### `generate_summary(aggregated, title) -> dict`
Creates a summary report from aggregated data, including category percentages of the grand total.

## What to Test

Write tests in `tests/` (create any test files you need). Consider:

- **Happy paths**: Normal inputs that should work correctly
- **Edge cases**: Empty inputs, single records, missing fields
- **Data quality**: Quoted CSV fields, whitespace in values, special characters
- **Numeric precision**: Percentage calculations, floating point comparisons
- **Error handling**: Invalid inputs, type mismatches
- **Integration**: Chaining functions together (parse → transform → aggregate → summarize)

## Running Tests

```bash
pip install -r requirements.txt
pytest tests/ -v
```

## File Structure

```
src/
  __init__.py
  processor.py         ← The module to test (DO NOT MODIFY)
tests/
  __init__.py
  conftest.py          ← Ensures src/ is importable
  test_processor.py    ← YOUR TESTS GO HERE (create this file)
```

## Tips

- Focus on writing tests that would **catch real bugs**, not just verify the obvious
- Test with data that has commas inside quoted fields
- Test with records that have some optional fields empty
- Test that category aggregation handles whitespace consistently
- Verify percentage calculations are precise (not truncated)
- You may create multiple test files if you prefer organization
