# View Canonical Price List Summary

Show a summary of the current canonical price list without opening the full file. Quick way to see what's in your price list.

## Instructions

Run the price list summary script:

```bash
uv run scripts/view_pricelist_summary.py
```

This will display:
- Total number of items
- Number of items by main category (top 10)
- Number of items by supplier (top 5)
- Price range (min/max)
- Last updated timestamp (most recent)
- Sample items from top categories

## Notes

- This is read-only, no changes are made
- Provides a quick overview without opening the full CSV
- If the user requests a different analysis, customize the script or create a new one

