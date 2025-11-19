# Create Recipe

Create a new recipe markdown file from user input.

## Instructions

1. Ask the user for the recipe name (in English and original language if applicable)
2. Ask the user for ingredients with quantities:
   - Prompt for ingredients one category at a time if multiple sections
   - Allow the user to provide ingredients in a natural format
   - If the user provides a list, parse it into the standard format
3. Ask the user for preparation steps/instructions:
   - If the user provides steps, format them as a numbered list
   - If the user wants to add them later, create a placeholder
4. Ask for any notes, variations, or source attribution (optional)
5. Create a markdown file in the `recipes/` directory:
   - Use a kebab-case filename (e.g., `korean-beef-bulgogi.md`)
   - Include a properly formatted recipe with all provided information
6. Show the user a summary of the created recipe file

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

1. Step one
2. Step two
3. Step three

## Notes

- Any variations or tips
- Dietary information
- Cooking time estimates

---

_Source: [Original source or "Personal recipe"]_
```

## Notes

- Creates a `recipes/` directory if it doesn't exist
- Handles multi-category ingredient lists when applicable
- Formats instructions as numbered steps
- Allows for incomplete recipes that can be edited later
- Uses kebab-case for filenames (e.g., "Korean Beef Bulgogi" → `korean-beef-bulgogi.md`)
- Preserves exact quantities and measurements from user input

## Example Usage

User provides recipe details through conversational input, and the command generates a structured markdown file that can be easily edited, searched, and shared.

## Flexible Input

The command should handle various input styles:
- Structured lists (bullet points, numbered)
- Free-form text descriptions
- Partial information (with placeholders for missing sections)
- Copy-pasted recipes from other sources

The agent should parse and format the input into the standard recipe structure.

