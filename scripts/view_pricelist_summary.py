# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "pandas",
#     "rich",
# ]
# ///

import pandas as pd
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from datetime import datetime

console = Console()

# Read the CSV
df = pd.read_csv('data/canonical_pricelist.csv')

# Convert price to numeric
df['price_per_buying_unit'] = pd.to_numeric(df['price_per_buying_unit'], errors='coerce')

# Basic statistics
total_items = len(df)
categories = df['main_category'].value_counts().head(10)
suppliers = df['supplier_name'].value_counts().head(5)
price_min = df['price_per_buying_unit'].min()
price_max = df['price_per_buying_unit'].max()

# Last updated
df['last_updated_dt'] = pd.to_datetime(df['last_updated'], errors='coerce')
most_recent = df['last_updated_dt'].max()

# Print header
console.print("\n")
console.print(Panel.fit(
    "[bold cyan]📊 Canonical Price List Summary[/bold cyan]",
    border_style="cyan"
))

# Total items
console.print(f"\n[bold]Total Items:[/bold] [green]{total_items:,}[/green]\n")

# Categories table
cat_table = Table(title="Top 10 Categories", box=box.ROUNDED, show_header=True)
cat_table.add_column("Category", style="cyan", no_wrap=False)
cat_table.add_column("Count", style="green", justify="right")
cat_table.add_column("% of Total", style="yellow", justify="right")

for category, count in categories.items():
    percentage = (count / total_items) * 100
    cat_table.add_row(str(category), str(count), f"{percentage:.1f}%")

console.print(cat_table)
console.print()

# Suppliers table
sup_table = Table(title="Top 5 Suppliers", box=box.ROUNDED, show_header=True)
sup_table.add_column("Supplier", style="cyan", no_wrap=False)
sup_table.add_column("Count", style="green", justify="right")
sup_table.add_column("% of Total", style="yellow", justify="right")

for supplier, count in suppliers.items():
    percentage = (count / total_items) * 100
    sup_table.add_row(str(supplier), str(count), f"{percentage:.1f}%")

console.print(sup_table)
console.print()

# Price range
console.print(f"[bold]Price Range:[/bold]")
console.print(f"  • Minimum: [green]AED {price_min:.2f}[/green]")
console.print(f"  • Maximum: [red]AED {price_max:.2f}[/red]")
console.print()

# Last updated
if pd.notna(most_recent):
    console.print(f"[bold]Last Updated:[/bold] [cyan]{most_recent.strftime('%Y-%m-%d %H:%M:%S')}[/cyan]\n")

# Sample items from different categories
console.print(Panel.fit("[bold]Sample Items by Category[/bold]", border_style="magenta"))

# Get top 3 categories and show 3 items each
for i, (category, _) in enumerate(categories.head(3).items()):
    cat_items = df[df['main_category'] == category].head(3)
    
    sample_table = Table(title=f"{category}", box=box.SIMPLE, show_header=True)
    sample_table.add_column("Item Name", style="cyan", no_wrap=False, width=40)
    sample_table.add_column("Supplier", style="yellow", width=25)
    sample_table.add_column("Price", style="green", justify="right")
    sample_table.add_column("Unit", style="white", justify="center")
    
    for _, item in cat_items.iterrows():
        price_str = f"AED {item['price_per_buying_unit']:.2f}" if pd.notna(item['price_per_buying_unit']) else "N/A"
        sample_table.add_row(
            str(item['base_item_name'])[:40],
            str(item['supplier_name'])[:25],
            price_str,
            str(item['buying_unit'])
        )
    
    console.print(sample_table)
    console.print()

console.print("[dim]💡 This is a read-only summary. No changes have been made to the price list.[/dim]\n")

