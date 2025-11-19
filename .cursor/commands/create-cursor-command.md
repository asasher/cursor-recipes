# Create Cursor Command

Create a new Cursor command for this project. This is a meta-command that helps you build other custom commands!

## Instructions

1. Ask the user what they want the command to do (what task/workflow should it automate?)

2. Ask for a command name (use kebab-case, e.g., "do-something-useful")

3. Create a markdown file at `.cursor/commands/<command-name>.md` with the following structure:

```markdown
# [Human-Readable Command Title]

[Brief description of what this command does - 1-2 sentences]

## Instructions

1. [Step 1 - be specific and actionable]
2. [Step 2 - include actual commands to run if needed]
   ```bash
   # example command
   ```
3. [Step 3 - what to show the user]
4. [Step 4 - any confirmations or follow-ups]

## Notes

- [Important context or warnings]
- [When to use this command]
- [Any related commands or alternatives]
```

4. Show the user the created command content

5. Remind the user:
   - Access it with `Cmd+Shift+P` (Mac) or `Ctrl+Shift+P` (Windows/Linux)
   - They can edit `.cursor/commands/<command-name>.md` to customize it
   - Commands are just markdown files with instructions for the AI

## Tips for Good Commands

- **Be specific**: Give clear, actionable steps
- **Include actual commands**: If running scripts, show the exact bash command
- **Think about edge cases**: What if file doesn't exist? What if user cancels?
- **Add context**: Use the Notes section for warnings, best practices, or related info
- **Keep it simple**: Each command should do ONE thing well

## Examples of Good Commands

- Process a specific file type (like our price list commands)
- Run a script with common flag combinations
- Generate reports or summaries
- Automate multi-step workflows
- Quick file operations (search, filter, transform)

## Notes

- Cursor commands are stored in `.cursor/commands/` as markdown files
- They guide AI agents through specific workflows
- Can be as simple or complex as needed
- Think of them as "programmable shortcuts" for common tasks
- You can create commands for any repetitive task in this project!

