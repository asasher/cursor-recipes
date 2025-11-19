# Create Ingredients List

Automatically create ingredient CSV files for recipes that don't have them yet.

## Instructions

1. Scan the `recipes/` directory for all markdown files (.md)
2. For each recipe file:
   - Check if it already has an "Ingredient Data" section with a CSV link
   - If not, extract all ingredients from the "Ingredients" section
   - Create a CSV file with ingredient pricing data
   - Add a link to the CSV in the markdown file
3. For each ingredient found in the recipe:
   - Extract the ingredient name, quantity, and unit from the markdown
   - Use grep to search `data/canonical_pricelist.csv` for matching ingredients
   - Match ingredients intelligently (e.g., "Squid" might match "Squid" in the pricelist)
   - If multiple prices exist for the same ingredient, always take the highest price
   - Record the following columns:
     - name (ingredient name from recipe)
     - quantity (from recipe)
     - unit (from recipe)
     - buying_unit (from canonical_pricelist.csv)
     - price_per_buying_unit (from canonical_pricelist.csv)
4. Create a CSV file in the `data/` directory with the format: `{recipe-name}-ingredients.csv`
5. Add an "Ingredient Data" section to the recipe markdown if it doesn't exist:

```markdown
## Ingredient Data

See ingredient pricing and details: [{recipe-name}-ingredients.csv](../data/{recipe-name}-ingredients.csv)
```

6. Show a summary of processed recipes and any ingredients that couldn't be matched

## CSV Output Format

The ingredient CSV should have these columns:

- `name`: The ingredient name from the recipe
- `quantity`: The quantity needed from the recipe
- `unit`: The unit of measurement from the recipe
- `buying_unit`: The unit used for purchasing (from pricelist)
- `price_per_buying_unit`: The price per buying unit (from pricelist)

Example:

```csv
name,quantity,unit,buying_unit,price_per_buying_unit
Squid,80,gm,1kg,45.0
Prawn,80,gm,1kg,68.0
Onion,10,gm,1kg,2.5
```

## Matching Guidelines

- Use grep with case-insensitive search (`-i` flag) to find ingredients in the pricelist
- When searching, use partial matches (e.g., search for "squid" to find "SQUID WHOLE CLEAN")
- If multiple matches exist, take the one with the highest price
- Common ingredient mappings to be aware of:
  - "Egg" → search for "egg" in pricelist
  - "Oil" → might match "cooking oil" or specific oils
  - "Sugar" → search for "sugar"
  - "Garlic" → search for "garlic"
  - Generic terms like "noodles" may need manual review
- Don't perform any arithmetic calculations or unit conversions
- Focus only on extracting the correct data from the pricelist

## Notes

- If an ingredient cannot be found in the pricelist, leave `buying_unit` and `price_per_buying_unit` empty in the CSV
- The canonical_pricelist.csv is a large file (600+ lines), so use grep rather than reading it entirely
- Don't modify existing ingredient CSV files, only create new ones
- If a recipe already has an "Ingredient Data" section with a CSV link, skip it
- Preserve the exact formatting and structure of the original recipe markdown

## Calculating Ingredient Costs

After creating the ingredient CSV files, you can calculate the actual costs using the cost calculation script:

```bash
# Calculate costs for all ingredient CSV files (display only)
uv run scripts/calculate_ingredient_costs.py

# Calculate costs for a specific recipe
uv run scripts/calculate_ingredient_costs.py --recipe jajangmyeon

# Calculate and UPDATE the CSV files with cost columns
uv run scripts/calculate_ingredient_costs.py --update

# Calculate costs for specific CSV files
uv run scripts/calculate_ingredient_costs.py data/jajangmyeon-ingredients.csv
```

The script will:

- Read each ingredient CSV file
- Calculate min, max, and average costs for each ingredient
- Handle unit conversions automatically (g to kg, ml to L, etc.)
- Handle quantity ranges (e.g., "50-100 gm")
- Display a formatted table with costs for each ingredient
- Show total costs for the entire recipe (min/max/avg)
- Optionally update the CSV files with:
  - Three new columns: `min_cost`, `max_cost`, `avg_cost` for each ingredient
  - A TOTAL row at the bottom with the sum of all ingredient costs

## Example Usage

After running this command:

- Any recipe without ingredient pricing will get a CSV file
- CSV files are created in the `data/` directory
- Recipe markdown files are updated with links to their CSV files
- A summary shows which recipes were processed and any issues encountered
- Run the cost calculation script to see actual ingredient costs
