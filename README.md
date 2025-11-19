# Recipe Project

This project manages recipe data and maintains a canonical price list for ingredients and supplies.

## Directory Structure

```
recipes/
├── inbox/          # Drop zone for incoming price lists and data
├── archive/        # Archived/processed files
├── scripts/        # Utility scripts for data processing
├── data/           # Canonical data files
│   └── canonical_pricelist.csv  # Source of truth for all prices
└── README.md       # This file
```

## Price List Management

### Overview

The canonical price list (`data/canonical_pricelist.csv`) serves as the single source of truth for all ingredient and supply pricing. This file is automatically updated using the `update_pricelist.py` script.

### Canonical Price List Structure

The canonical price list contains the following fields:

- **Supplier Information:**

  - `supplier_item_name` - Name of the item from supplier
  - `supplier_item_code` - Barcode/SKU
  - `supplier_name` - Name of the supplier
  - `buying_unit` - Unit of purchase (e.g., "1kg", "200ml")
  - `price_per_buying_unit` - Price per unit

- **Base Item Details:**

  - `base_item_name` - Standardized ingredient name
  - `main_category` - Primary category (e.g., "Dairy", "Dry Goods")
  - `sub_category` - Sub-category (e.g., "Spices", "Butter & Ghee")
  - `base_unit` - Standard unit of measurement (e.g., "Kg", "L")

- **Operations:**

  - `cost_center` - Where item is used (e.g., "Kitchen")
  - `package_multiplier` - Conversion factor for larger packages
  - `larger_package_name` - Name of bulk package option
  - `par_level` - Target inventory level
  - `min_level` - Minimum inventory level

- **Accounting:**

  - `is_taxable` - Whether item is subject to tax
  - `prep_wastage_percent` - Expected waste percentage during prep
  - `affects_cogs` - Whether item affects Cost of Goods Sold

- **Metadata:**
  - `last_updated` - ISO timestamp of last update
  - `source_file` - Origin of the data

### Updating the Price List

#### Basic Usage

To update the canonical price list with a new file:

```bash
uv run scripts/update_pricelist.py "inbox/Product List WIP.xlsx"
```

This will:

1. Read the new price list from the inbox
2. Auto-detect the format
3. Merge with existing canonical price list (updating existing items, adding new ones)
4. Save to `data/canonical_pricelist.csv`
5. **Automatically move the processed file to `archive/`** (so you know it's been processed)

#### Advanced Options

```bash
# Specify custom output location
uv run scripts/update_pricelist.py "inbox/new_prices.csv" --output data/my_pricelist.csv

# Replace entire price list instead of merging
uv run scripts/update_pricelist.py "inbox/new_prices.xlsx" --no-merge

# Keep file in inbox (don't archive)
uv run scripts/update_pricelist.py "inbox/prices.xlsx" --no-archive

# Use custom archive directory
uv run scripts/update_pricelist.py "inbox/prices.xlsx" --archive-dir old_pricelists

# Output as Excel instead of CSV
uv run scripts/update_pricelist.py "inbox/prices.csv" --format excel --output data/pricelist.xlsx

# View help and all options
uv run scripts/update_pricelist.py --help
```

### Workflow

1. **Receive Price List**: Drop new price list files into the `inbox/` folder
2. **Run Update Script**: Execute the update script with the new file
3. **Review Changes**: Check the output summary to see what was updated
4. **Verify Archive**: The script automatically moves processed files to `archive/`
5. **Commit Changes**: Commit the updated canonical price list to version control

Example workflow:

```bash
# Update with new price list (file will be auto-archived)
uv run scripts/update_pricelist.py "inbox/November_2025_Prices.xlsx"

# Review what changed
git diff data/canonical_pricelist.csv

# Verify the file was archived
ls -l archive/

# Commit the changes
git add data/canonical_pricelist.csv
git commit -m "Update price list from November 2025"
```

**Note**: The script automatically moves processed files to `archive/` with timestamp-based naming if duplicates exist, so you always know which files have been processed.

### Supported Input Formats

The script currently supports:

- **Excel files** (`.xlsx`, `.xls`)
  - "Product List WIP" format - auto-detected
  - Custom formats can be added to the script
- **CSV files** (`.csv`)
  - Must have headers matching canonical format
  - Or can be added as a new parser function

### Adding Support for New Formats

If you receive a price list in a different format:

1. Open `scripts/update_pricelist.py`
2. Add a new parser function following the pattern of `parse_product_list_wip_format()`
3. The parser should return a DataFrame with the canonical column names
4. Add format detection logic in the `read_price_list()` function

Example parser template:

```python
def parse_new_format(df):
    """Parse a new price list format."""

    # Map source columns to canonical names
    column_mapping = {
        'Source Column Name': 'canonical_column_name',
        'Item Name': 'supplier_item_name',
        'Price': 'price_per_buying_unit',
        # ... etc
    }

    # Select and rename columns
    df = df.rename(columns=column_mapping)

    # Clean up data types
    df['price_per_buying_unit'] = pd.to_numeric(df['price_per_buying_unit'], errors='coerce')

    # Add metadata
    df['last_updated'] = datetime.now().isoformat()
    df['source_file'] = 'imported'

    return df
```

### Merge Behavior

By default, the script merges new data with existing data:

- **Matching items** (by `supplier_item_code`) are **updated** with new information
- **New items** are **added** to the price list
- **Existing items not in the new list** are **preserved**

This ensures you maintain a complete history while updating prices and details.

### Data Quality

The script includes automatic data cleaning:

- Numeric fields are converted to proper types
- Invalid values are converted to NaN
- Duplicates are removed (keeping the latest entry)
- Results are sorted by category and item name

## Scripts

### `update_pricelist.py`

The main price list management script. See "Price List Management" section above for details.

**Requirements:**

- Python 3.13+
- Dependencies managed via uv (pandas, openpyxl)

**Installation:**
Dependencies are automatically installed by `uv` when running the script.

### `view_pricelist_summary.py`

Quick summary view of the canonical price list without opening the full CSV file.

**Usage:**

```bash
uv run scripts/view_pricelist_summary.py
```

**Output:**

- Total number of items
- Top 10 categories with counts and percentages
- Top 5 suppliers with counts and percentages
- Price range (minimum and maximum)
- Last updated timestamp
- Sample items from top categories

**Requirements:**

- Python 3.13+
- Dependencies managed via uv (pandas, rich)

**Notes:**

- Read-only operation - no changes are made to the price list
- Useful for quick overview before/after updates
- For custom analysis, modify the script or create a new one

## Development

This project uses `uv` for Python dependency management. All scripts include inline metadata for dependency specification.

### Running Scripts

Always run scripts using `uv`:

```bash
uv run scripts/script_name.py
```

This ensures dependencies are automatically managed and isolated.

## Notes

- Always commit the canonical price list after updates
- Keep source files in inbox until processed, then move to archive
- The canonical price list is the source of truth - do not edit manually unless necessary
- If manual edits are needed, document them in git commit messages
