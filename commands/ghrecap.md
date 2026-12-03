---
description: Build your GitHub year in review card, asking which year and whether to count private repos
argument-hint: "[year] [private]"
allowed-tools: AskUserQuestion, Bash(gh auth status:*), Bash(python3 ${CLAUDE_PLUGIN_ROOT}/skills/gh-recap/scripts/recap.py:*)
---

Build the user's GitHub recap card with the gh-recap script. Arguments given: `$ARGUMENTS`

1. Run `gh auth status`. If `gh` is missing or not signed in, tell the user to install the
   GitHub CLI (https://cli.github.com) or run `gh auth login` themselves, and stop.
   Never ask for, read or handle a token.

2. Ask what the arguments do not already answer, in one AskUserQuestion call, in the user's
   language (Turkish if they write Turkish), recommended option first:
   - **Year**: this year, last year; "Other" lets them type one.
   - **Repos**: public only, or public + private (private ones appear as numbers only, never by name).

   Ask nothing else: template, language and accent color are all switchable in the page.

3. Run the script. Add `--private` only when the user chose private repositories.
   Use `--lang tr` when the user writes Turkish, otherwise `--lang en`.

   ```bash
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/gh-recap/scripts/recap.py" --year <year> --lang <en|tr> [--private]
   ```

   It takes 10–60 seconds, writes `gh-recap-<year>.html` to the current folder and opens it.

4. Reply in the user's language with a short summary from the script's output (contributions,
   commits, best streak, top languages) and the card's path. Mention that the page can switch
   template, language and accent color, and has a PNG download button.

Never write private repository names into a reply or file, and never upload or post the card.
If the script fails, show the error line and the likely fix (`gh auth login`, or `gh auth refresh`
for SSO organizations).
