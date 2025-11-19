# Process Recipe Images

Automatically find and process recipe images in the inbox folder, creating markdown files for each recipe.

## Instructions

1. Search the `inbox/` folder for image files (.jpg, .jpeg, .png)
2. List all found recipe images to the user
3. Read each image and extract recipe information including:

   - Recipe name (in English and original language if applicable)
   - Ingredients with quantities
   - Preparation steps (if visible)
   - Any notes or variations

4. Create a markdown file in the `recipes/` directory for each recipe:

   - Use a kebab-case filename (e.g., `korean-beef-bulgogi.md`)
   - Include a properly formatted recipe with sections for:
     - Title with original language name if applicable
     - Ingredients (organized by category if multiple sections)
     - Instructions section (with placeholder if not in image)
     - Source attribution

5. Move processed images to the `archive/` folder
6. Show the user a summary of created recipe files

## Output Format

Each recipe markdown file should follow this structure:

```markdown
# Recipe Name (Original Language)

**English Description**

## Ingredients

### Category (if applicable)

- Ingredient - quantity
- Ingredient - quantity

## Instructions

[Add cooking instructions here]

---

_Source: [Original source]_
```

## Notes

- Creates a `recipes/` directory if it doesn't exist
- Automatically detects all image formats (.jpg, .jpeg, .png)
- Organizes ingredients by category when multiple sections exist
- Archives processed images to keep inbox clean
- If no recipe images found in inbox, inform the user
- Preserves exact quantities and measurements from the original images

## Example Usage

After running this command, recipe images are converted to structured markdown files that can be easily edited, searched, and shared.
