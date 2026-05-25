# profiles

`profiles/` contains persona definition files used by the chat application.

Each profile describes a character and how it should behave.

Typical fields:
- `meta` - character metadata such as `name`, `emoji`, `color`, `greeting`, and `farewell`.
- `prompt` - the system prompt or persona instructions used by the model.

How to add a character:
1. Create a new file under `profiles/` (for example `new-character.md`).
2. Add a `meta` section with the character’s display properties.
3. Add a `prompt` section describing the persona and behavior.

The app loads available characters from `profiles/` at runtime.
