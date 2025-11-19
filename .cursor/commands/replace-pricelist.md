# Replace Price List

Replace the entire canonical price list with a new one (does NOT merge). Use this when you want to start fresh with a completely new price list.

## Instructions

1. Warn the user that this will REPLACE the entire canonical price list (not merge)
2. Ask for confirmation before proceeding
3. If confirmed, ask which price list file to use (default to selected file if available)
4. Run the update_pricelist.py script with the --no-merge flag:
   ```bash
   uv run scripts/update_pricelist.py "<file_path>" --no-merge
   ```
5. Show the results summary to the user
6. Confirm that the file was archived successfully

## Notes

- ⚠️ WARNING: This replaces the entire price list, not merge
- All existing data will be replaced with the new file
- The old canonical price list will be overwritten
- Use this when you have a complete new price list and don't want to merge with old data

