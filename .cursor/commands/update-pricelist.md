# Update Price List

Process a price list file and merge it with the canonical price list. The file will be automatically archived after processing.

## Instructions

1. Ask the user which price list file they want to process (default to the selected file if one is selected in the file tree)
2. Run the update_pricelist.py script with the specified file:
   ```bash
   uv run scripts/update_pricelist.py "<file_path>"
   ```
3. Show the results summary to the user
4. Confirm that the file was archived successfully

## Notes

- This will merge the new prices with existing data (updates existing items, adds new ones)
- The processed file will be automatically moved to the `archive/` folder
- The canonical price list is at `data/canonical_pricelist.csv`

