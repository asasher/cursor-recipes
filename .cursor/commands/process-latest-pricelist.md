# Process Latest Price List

Automatically find and process the newest price list file in the inbox folder. Perfect for quick processing without having to specify a file.

## Instructions

1. Search the `inbox/` folder for price list files (.xlsx, .xls, .csv)
2. Find the most recently modified file
3. Show the user which file was found and ask for confirmation
4. If confirmed, run the update_pricelist.py script:
   ```bash
   uv run scripts/update_pricelist.py "inbox/<filename>"
   ```
5. Show the results summary to the user
6. Confirm that the file was archived successfully

## Notes

- Automatically detects the newest price list file in inbox
- Looks for .xlsx, .xls, and .csv files
- Merges with existing canonical price list
- File will be automatically archived after processing
- If no price list files found in inbox, inform the user

