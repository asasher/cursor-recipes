# Update Price List (No Archive)

Process a price list file and merge it with the canonical price list WITHOUT moving the file to archive. Useful when you want to keep the file in its current location.

## Instructions

1. Ask the user which price list file they want to process (default to the selected file if one is selected in the file tree)
2. Run the update_pricelist.py script with the --no-archive flag:
   ```bash
   uv run scripts/update_pricelist.py "<file_path>" --no-archive
   ```
3. Show the results summary to the user
4. Inform the user that the file was kept in place (not archived)

## Notes

- This will merge the new prices with existing data
- The file will NOT be moved to archive
- Useful for testing or when you want to process the same file multiple times

