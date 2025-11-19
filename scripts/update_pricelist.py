#!/usr/bin/env python3
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "pandas>=2.0",
#     "openpyxl>=3.1",
# ]
# ///

"""
Price List Update Script

This script reads price lists from various formats (Excel, CSV) and updates
a canonical price list maintained as the source of truth.

Usage:
    uv run scripts/update_pricelist.py <input_file> [--output <output_file>]

Examples:
    uv run scripts/update_pricelist.py "inbox/Product List WIP.xlsx"
    uv run scripts/update_pricelist.py inbox/new_prices.csv --output data/canonical_pricelist.csv
"""

import argparse
import sys
import shutil
from pathlib import Path
from datetime import datetime
import pandas as pd


def parse_product_list_wip_format(df):
    """
    Parse the 'Product List WIP' Excel format.
    
    This format has headers in the first row with section markers,
    and the actual column names span multiple unnamed columns.
    """
    # The first row contains the actual column names
    # Let's use the first row as column names
    df.columns = df.iloc[0]
    df = df.iloc[1:].reset_index(drop=True)
    
    # Define the column mapping for this format
    column_mapping = {
        'Supplier Item Name': 'supplier_item_name',
        'Supplier Item Code': 'supplier_item_code',
        'Supplier Name': 'supplier_name',
        'Buying Unit': 'buying_unit',
        'Price Per Buying Unit': 'price_per_buying_unit',
        'Base Item / Ingredient Name': 'base_item_name',
        'Main Category': 'main_category',
        'Sub Category': 'sub_category',
        'Base Unit': 'base_unit',
        'Available in (optional)': 'cost_center',
        'Base package multiplier (optional)': 'package_multiplier',
        'Larger Package name (optional)': 'larger_package_name',
        'Par Level (per base unit) / Optional': 'par_level',
        'Min Level (per base unit) / Optional': 'min_level',
        'Is this item taxable?': 'is_taxable',
        'Base Item Prep Wastage (%)': 'prep_wastage_percent',
        'Does this item affect COGS (Optional: yes/no)': 'affects_cogs',
    }
    
    # Select and rename columns that exist
    available_columns = {old: new for old, new in column_mapping.items() if old in df.columns}
    df = df[list(available_columns.keys())].rename(columns=available_columns)
    
    # Clean up data types
    if 'price_per_buying_unit' in df.columns:
        df['price_per_buying_unit'] = pd.to_numeric(df['price_per_buying_unit'], errors='coerce')
    
    if 'package_multiplier' in df.columns:
        df['package_multiplier'] = pd.to_numeric(df['package_multiplier'], errors='coerce')
    
    if 'par_level' in df.columns:
        df['par_level'] = pd.to_numeric(df['par_level'], errors='coerce')
    
    if 'min_level' in df.columns:
        df['min_level'] = pd.to_numeric(df['min_level'], errors='coerce')
    
    if 'prep_wastage_percent' in df.columns:
        df['prep_wastage_percent'] = pd.to_numeric(df['prep_wastage_percent'], errors='coerce')
    
    # Add metadata
    df['last_updated'] = datetime.now().isoformat()
    df['source_file'] = 'imported'
    
    return df


def read_price_list(file_path):
    """
    Read a price list from various formats and return a standardized DataFrame.
    
    Args:
        file_path: Path to the input file
        
    Returns:
        pandas.DataFrame with standardized columns
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        print(f"Error: File not found: {file_path}")
        sys.exit(1)
    
    print(f"Reading file: {file_path}")
    
    # Determine file type and read accordingly
    if file_path.suffix.lower() in ['.xlsx', '.xls']:
        try:
            # Try to read the first sheet
            df = pd.read_excel(file_path, sheet_name=0)
            
            # Detect format based on column structure
            if '1 - Supplier Item Details' in df.columns:
                print("Detected format: Product List WIP")
                df = parse_product_list_wip_format(df)
            else:
                print("Using standard Excel format")
                # Assume it's already in canonical format
                pass
        except Exception as e:
            print(f"Error reading Excel file: {e}")
            sys.exit(1)
    
    elif file_path.suffix.lower() == '.csv':
        try:
            df = pd.read_csv(file_path)
            print("Read CSV file")
        except Exception as e:
            print(f"Error reading CSV file: {e}")
            sys.exit(1)
    
    else:
        print(f"Error: Unsupported file format: {file_path.suffix}")
        sys.exit(1)
    
    print(f"Loaded {len(df)} items")
    return df


def merge_price_lists(canonical_df, new_df):
    """
    Merge new price list with canonical price list.
    
    Updates existing items based on supplier_item_code and adds new items.
    
    Args:
        canonical_df: Existing canonical price list
        new_df: New price list to merge
        
    Returns:
        Merged DataFrame
    """
    if canonical_df is None or canonical_df.empty:
        print("No existing canonical price list found. Creating new one.")
        return new_df
    
    print(f"Merging with existing canonical price list ({len(canonical_df)} items)")
    
    # Identify key column for merging (prefer supplier_item_code, fallback to item name)
    merge_key = None
    if 'supplier_item_code' in canonical_df.columns and 'supplier_item_code' in new_df.columns:
        merge_key = 'supplier_item_code'
    elif 'supplier_item_name' in canonical_df.columns and 'supplier_item_name' in new_df.columns:
        merge_key = 'supplier_item_name'
    elif 'base_item_name' in canonical_df.columns and 'base_item_name' in new_df.columns:
        merge_key = 'base_item_name'
    
    if merge_key:
        print(f"Merging on key: {merge_key}")
        
        # Remove duplicates within new_df based on merge_key
        new_df = new_df.drop_duplicates(subset=[merge_key], keep='last')
        
        # Identify items to update vs add
        new_keys = set(new_df[merge_key].dropna())
        canonical_keys = set(canonical_df[merge_key].dropna())
        
        updating = new_keys & canonical_keys
        adding = new_keys - canonical_keys
        
        print(f"  - Updating {len(updating)} existing items")
        print(f"  - Adding {len(adding)} new items")
        
        # Update existing items
        canonical_df = canonical_df[~canonical_df[merge_key].isin(updating)]
        
        # Combine
        result = pd.concat([canonical_df, new_df], ignore_index=True)
    else:
        print("Warning: No common merge key found. Appending all items.")
        result = pd.concat([canonical_df, new_df], ignore_index=True)
    
    # Sort by category and item name
    sort_columns = []
    if 'main_category' in result.columns:
        sort_columns.append('main_category')
    if 'sub_category' in result.columns:
        sort_columns.append('sub_category')
    if 'base_item_name' in result.columns:
        sort_columns.append('base_item_name')
    elif 'supplier_item_name' in result.columns:
        sort_columns.append('supplier_item_name')
    
    if sort_columns:
        result = result.sort_values(sort_columns).reset_index(drop=True)
    
    print(f"Final price list: {len(result)} items")
    return result


def main():
    parser = argparse.ArgumentParser(
        description='Update canonical price list from various input formats',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    parser.add_argument('input_file', help='Input price list file (Excel or CSV)')
    parser.add_argument('--output', '-o', 
                       default='data/canonical_pricelist.csv',
                       help='Output canonical price list file (default: data/canonical_pricelist.csv)')
    parser.add_argument('--format', choices=['csv', 'excel'], default='csv',
                       help='Output format (default: csv)')
    parser.add_argument('--no-merge', action='store_true',
                       help='Replace canonical price list instead of merging')
    parser.add_argument('--no-archive', action='store_true',
                       help='Do not move processed file to archive folder')
    parser.add_argument('--archive-dir', default='archive',
                       help='Archive directory (default: archive)')
    
    args = parser.parse_args()
    
    # Read new price list
    new_df = read_price_list(args.input_file)
    
    # Read existing canonical price list if it exists
    output_path = Path(args.output)
    canonical_df = None
    
    if not args.no_merge and output_path.exists():
        print(f"\nReading existing canonical price list: {output_path}")
        try:
            if output_path.suffix.lower() == '.csv':
                canonical_df = pd.read_csv(output_path)
            else:
                canonical_df = pd.read_excel(output_path)
            print(f"Loaded {len(canonical_df)} existing items")
        except Exception as e:
            print(f"Warning: Could not read existing canonical price list: {e}")
            canonical_df = None
    
    # Merge or replace
    if args.no_merge:
        print("\nReplacing canonical price list (--no-merge flag set)")
        result_df = new_df
    else:
        print("\nMerging price lists...")
        result_df = merge_price_lists(canonical_df, new_df)
    
    # Ensure output directory exists
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Write output
    print(f"\nWriting canonical price list to: {output_path}")
    if args.format == 'csv' or output_path.suffix.lower() == '.csv':
        result_df.to_csv(output_path, index=False)
    else:
        result_df.to_excel(output_path, index=False)
    
    print(f"\n✅ Successfully updated canonical price list!")
    print(f"   Total items: {len(result_df)}")
    print(f"   Output file: {output_path}")
    
    # Display summary statistics
    if 'main_category' in result_df.columns:
        print(f"\nCategories:")
        category_counts = result_df['main_category'].value_counts()
        for cat, count in category_counts.head(10).items():
            print(f"   - {cat}: {count} items")
        if len(category_counts) > 10:
            print(f"   ... and {len(category_counts) - 10} more categories")
    
    # Archive the source file
    if not args.no_archive:
        archive_file(args.input_file, args.archive_dir)


def archive_file(file_path, archive_dir='archive'):
    """
    Move processed file to archive directory.
    
    Args:
        file_path: Path to file to archive
        archive_dir: Archive directory path
    """
    source_path = Path(file_path)
    
    if not source_path.exists():
        print(f"\n⚠️  Source file not found, skipping archive: {source_path}")
        return
    
    # Create archive directory if it doesn't exist
    archive_path = Path(archive_dir)
    archive_path.mkdir(parents=True, exist_ok=True)
    
    # Determine destination path
    dest_path = archive_path / source_path.name
    
    # Handle file name conflicts by adding timestamp
    if dest_path.exists():
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        stem = dest_path.stem
        suffix = dest_path.suffix
        dest_path = archive_path / f"{stem}_{timestamp}{suffix}"
    
    try:
        print(f"\n📦 Archiving processed file...")
        print(f"   From: {source_path}")
        print(f"   To:   {dest_path}")
        shutil.move(str(source_path), str(dest_path))
        print(f"   ✅ File archived successfully!")
    except Exception as e:
        print(f"\n⚠️  Warning: Could not archive file: {e}")
        print(f"   You may need to manually move: {source_path} -> {archive_dir}/")


if __name__ == '__main__':
    main()

