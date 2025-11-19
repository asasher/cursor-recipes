#!/usr/bin/env python3
# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "pandas",
#     "rich",
# ]
# ///

"""
Calculate ingredient costs for recipe CSV files.

This script reads ingredient CSV files and calculates:
- Cost per ingredient based on quantity and price
- Total cost for the recipe
- Adds calculated columns to the CSV
"""

import csv
import sys
from pathlib import Path
from typing import Dict, List, Tuple
from rich.console import Console
from rich.table import Table

console = Console()


def parse_quantity(quantity_str: str) -> Tuple[float, float]:
    """
    Parse quantity string and return min and max values.
    Examples: "80" -> (80, 80), "50-100" -> (50, 100), "180-200" -> (180, 200)
    """
    quantity_str = str(quantity_str).strip()
    if '-' in quantity_str:
        parts = quantity_str.split('-')
        return float(parts[0]), float(parts[1])
    else:
        val = float(quantity_str)
        return val, val


def parse_buying_unit(buying_unit: str) -> Tuple[float, str]:
    """
    Parse buying unit string to extract numeric value and unit.
    Examples: "1kg" -> (1, "kg"), "200ml" -> (200, "ml"), "500g" -> (500, "g")
    """
    buying_unit = str(buying_unit).strip().lower()
    
    # Extract numeric part and unit part
    numeric = ""
    unit = ""
    for char in buying_unit:
        if char.isdigit() or char == '.':
            numeric += char
        else:
            unit += char
    
    if not numeric:
        return 1.0, buying_unit
    
    return float(numeric), unit.strip()


def convert_to_base_unit(value: float, unit: str) -> Tuple[float, str]:
    """
    Convert units to base units (kg for weight, L for volume).
    Returns (converted_value, base_unit)
    """
    unit = unit.lower().strip()
    
    # Weight conversions to kg
    if unit in ['g', 'gm', 'gram', 'grams']:
        return value / 1000, 'kg'
    elif unit in ['kg', 'kgs', 'kilogram', 'kilograms']:
        return value, 'kg'
    
    # Volume conversions to L
    elif unit in ['ml', 'milliliter', 'milliliters']:
        return value / 1000, 'L'
    elif unit in ['l', 'ltr', 'liter', 'liters']:
        return value, 'L'
    
    # Keep as is if no conversion
    return value, unit


def calculate_ingredient_cost(quantity_str: str, recipe_unit: str, 
                             buying_unit_str: str, price_per_buying_unit: str) -> Dict:
    """
    Calculate cost for an ingredient.
    Returns dict with min_cost, max_cost, and avg_cost.
    """
    try:
        # Parse quantity (might be range like "50-100")
        qty_min, qty_max = parse_quantity(quantity_str)
        
        # Parse buying unit (e.g., "1kg" -> 1, "kg")
        buying_qty, buying_unit = parse_buying_unit(buying_unit_str)
        
        # Convert recipe quantity to base unit
        recipe_qty_min, base_unit_recipe = convert_to_base_unit(qty_min, recipe_unit)
        recipe_qty_max, _ = convert_to_base_unit(qty_max, recipe_unit)
        
        # Convert buying quantity to base unit
        buying_qty_converted, base_unit_buying = convert_to_base_unit(buying_qty, buying_unit)
        
        # Check if units are compatible
        if base_unit_recipe != base_unit_buying:
            return {
                'min_cost': None,
                'max_cost': None,
                'avg_cost': None,
                'error': f'Unit mismatch: {base_unit_recipe} vs {base_unit_buying}'
            }
        
        # Parse price
        price = float(price_per_buying_unit)
        
        # Calculate cost per base unit
        price_per_base_unit = price / buying_qty_converted
        
        # Calculate costs
        min_cost = recipe_qty_min * price_per_base_unit
        max_cost = recipe_qty_max * price_per_base_unit
        avg_cost = (min_cost + max_cost) / 2
        
        return {
            'min_cost': round(min_cost, 2),
            'max_cost': round(max_cost, 2),
            'avg_cost': round(avg_cost, 2),
            'error': None
        }
    
    except Exception as e:
        return {
            'min_cost': None,
            'max_cost': None,
            'avg_cost': None,
            'error': str(e)
        }


def process_ingredient_csv(csv_path: Path, update_csv: bool = False) -> Dict:
    """
    Process an ingredient CSV file and calculate costs.
    
    Args:
        csv_path: Path to the ingredient CSV file
        update_csv: If True, update the CSV with calculated costs
    
    Returns:
        Dict with summary information
    """
    console.print(f"\n[bold cyan]Processing:[/bold cyan] {csv_path.name}")
    
    ingredients = []
    total_min_cost = 0
    total_max_cost = 0
    total_avg_cost = 0
    errors = []
    
    # Read the CSV
    with open(csv_path, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        
        for row in reader:
            name = row['name']
            
            # Skip empty rows or TOTAL row
            if not name or not name.strip() or name.strip().upper() == 'TOTAL':
                continue
            
            quantity = row['quantity']
            unit = row['unit']
            buying_unit = row.get('buying_unit', '')
            price = row.get('price_per_buying_unit', '')
            
            # Skip rows without quantity (likely summary rows)
            if not quantity or not quantity.strip():
                continue
            
            # Skip if missing price data
            if not buying_unit or not price:
                errors.append(f"{name}: Missing price data")
                row['min_cost'] = ''
                row['max_cost'] = ''
                row['avg_cost'] = ''
                ingredients.append(row)
                continue
            
            # Calculate cost
            result = calculate_ingredient_cost(quantity, unit, buying_unit, price)
            
            if result['error']:
                errors.append(f"{name}: {result['error']}")
                row['min_cost'] = ''
                row['max_cost'] = ''
                row['avg_cost'] = ''
            else:
                row['min_cost'] = result['min_cost']
                row['max_cost'] = result['max_cost']
                row['avg_cost'] = result['avg_cost']
                
                total_min_cost += result['min_cost']
                total_max_cost += result['max_cost']
                total_avg_cost += result['avg_cost']
            
            ingredients.append(row)
    
    # Create summary table
    table = Table(title=f"Ingredient Costs - {csv_path.stem}")
    table.add_column("Ingredient", style="cyan")
    table.add_column("Quantity", style="yellow")
    table.add_column("Min Cost", justify="right", style="green")
    table.add_column("Max Cost", justify="right", style="green")
    table.add_column("Avg Cost", justify="right", style="bold green")
    
    for ing in ingredients:
        min_c = f"{ing['min_cost']:.2f}" if ing['min_cost'] else "N/A"
        max_c = f"{ing['max_cost']:.2f}" if ing['max_cost'] else "N/A"
        avg_c = f"{ing['avg_cost']:.2f}" if ing['avg_cost'] else "N/A"
        
        table.add_row(
            ing['name'],
            f"{ing['quantity']} {ing['unit']}",
            min_c,
            max_c,
            avg_c
        )
    
    # Add totals row
    table.add_section()
    table.add_row(
        "[bold]TOTAL[/bold]",
        "",
        f"[bold]{total_min_cost:.2f}[/bold]",
        f"[bold]{total_max_cost:.2f}[/bold]",
        f"[bold]{total_avg_cost:.2f}[/bold]"
    )
    
    console.print(table)
    
    # Print errors if any
    if errors:
        console.print("\n[bold yellow]Warnings:[/bold yellow]")
        for error in errors:
            console.print(f"  • {error}")
    
    # Update CSV if requested
    if update_csv:
        # Add cost columns to fieldnames if not present
        new_fieldnames = list(fieldnames)
        if 'min_cost' not in new_fieldnames:
            new_fieldnames.extend(['min_cost', 'max_cost', 'avg_cost'])
        
        # Add total row
        total_row = {field: '' for field in new_fieldnames}
        total_row['name'] = 'TOTAL'
        total_row['min_cost'] = round(total_min_cost, 2)
        total_row['max_cost'] = round(total_max_cost, 2)
        total_row['avg_cost'] = round(total_avg_cost, 2)
        
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=new_fieldnames)
            writer.writeheader()
            writer.writerows(ingredients)
            # Add empty row before total for clarity
            writer.writerow({field: '' for field in new_fieldnames})
            writer.writerow(total_row)
        
        console.print(f"\n[green]✓[/green] Updated {csv_path.name} with calculated costs and totals")
    
    return {
        'file': csv_path.name,
        'total_min': total_min_cost,
        'total_max': total_max_cost,
        'total_avg': total_avg_cost,
        'error_count': len(errors)
    }


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Calculate ingredient costs from recipe CSV files'
    )
    parser.add_argument(
        'files',
        nargs='*',
        help='Ingredient CSV files to process (if not specified, processes all *-ingredients.csv files in data/)'
    )
    parser.add_argument(
        '--update',
        action='store_true',
        help='Update CSV files with calculated costs'
    )
    parser.add_argument(
        '--recipe',
        help='Process specific recipe by name (e.g., "jajangmyeon")'
    )
    
    args = parser.parse_args()
    
    # Determine which files to process
    data_dir = Path(__file__).parent.parent / 'data'
    
    if args.recipe:
        # Process specific recipe
        csv_files = [data_dir / f"{args.recipe}-ingredients.csv"]
    elif args.files:
        # Process specified files
        csv_files = [Path(f) for f in args.files]
    else:
        # Process all ingredient CSV files in data/
        csv_files = list(data_dir.glob('*-ingredients.csv'))
    
    if not csv_files:
        console.print("[yellow]No ingredient CSV files found.[/yellow]")
        return
    
    # Process each file
    summaries = []
    for csv_file in csv_files:
        if not csv_file.exists():
            console.print(f"[red]Error:[/red] File not found: {csv_file}")
            continue
        
        try:
            summary = process_ingredient_csv(csv_file, update_csv=args.update)
            summaries.append(summary)
        except Exception as e:
            console.print(f"[red]Error processing {csv_file.name}:[/red] {e}")
    
    # Print overall summary if multiple files
    if len(summaries) > 1:
        console.print("\n[bold cyan]═══ Overall Summary ═══[/bold cyan]")
        summary_table = Table()
        summary_table.add_column("Recipe", style="cyan")
        summary_table.add_column("Total Cost (min)", justify="right", style="green")
        summary_table.add_column("Total Cost (max)", justify="right", style="green")
        summary_table.add_column("Total Cost (avg)", justify="right", style="bold green")
        summary_table.add_column("Warnings", justify="center", style="yellow")
        
        for s in summaries:
            summary_table.add_row(
                s['file'].replace('-ingredients.csv', ''),
                f"{s['total_min']:.2f}",
                f"{s['total_max']:.2f}",
                f"{s['total_avg']:.2f}",
                str(s['error_count']) if s['error_count'] > 0 else "—"
            )
        
        console.print(summary_table)


if __name__ == '__main__':
    main()

