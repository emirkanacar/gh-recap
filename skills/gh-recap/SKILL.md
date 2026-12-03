---
name: gh-recap
description: Builds the user's GitHub year in review (contributions, commits, streaks, languages, top repos) as a shareable card, entirely on their machine through the GitHub CLI. Use when the user asks for their GitHub recap, wrapped, year in review, yearly stats or a card of their year on GitHub.
---

# gh recap

Turns a year of the user's GitHub activity into a card: one HTML file with three
designs (terminal, press, new year), English or Turkish, and a PNG download button.
Everything runs locally with the user's existing `gh` login. The only network calls
are GitHub's own API (through `gh`) and the user's avatar image.

## Steps

1. **Check gh.** Run `gh auth status`. If `gh` is missing, tell the user to install the
   GitHub CLI (https://cli.github.com). If it is not signed in, ask them to run
   `gh auth login` themselves. Never ask for, read or handle a token.

2. **Pick the options.** Ask only two things, and only what the user has not already said
   (for example when they called the skill on its own: `/ghrecap`, `/gh-recap` or `$gh-recap`):
   which year (this year or last year) and whether to count private repositories (public only,
   or public + private). Ask both in one go, with your question tool if you have one
   (AskUserQuestion in Claude Code), otherwise in one short message in chat, in the user's
   language. Do not ask about anything else; the page lets the user switch template, language
   and color.
   - Year: `--year <year>`.
   - Private repositories: add `--private` only when the user chose them. Private repositories
     then appear as numbers only, never by name.
   - Language: `--lang tr` when the user writes in Turkish, otherwise `--lang en`.
   - Template and color: the defaults, unless the user named one (`--style terminal|press|newyear`,
     `--accent orange|lime|sky|violet|rose`).

3. **Run the script** that sits next to this file (Python 3, standard library only):

   ```bash
   python3 <this skill's folder>/scripts/recap.py --year 2026 --lang en
   ```

   It takes 10–60 seconds, writes `gh-recap-<year>.html` to the current folder and opens it
   in the browser. `--out <file>` writes it elsewhere and `--no-open` skips the browser.
   `--json` prints the raw stats instead of writing a card.

4. **Report back** in the user's language: a short summary from the script's output (contributions,
   commits, best streak, top languages) and the card's path. Tell them the card has three
   designs and a PNG download button.

## Rules

- Never write private repository names or owners into a reply, file or card. The script
  already leaves them out; keep it that way when summarizing.
- Do not upload the card or the stats anywhere, and do not post them for the user.
  Sharing is the user's choice.
- If the script fails, show the error line and the likely fix (usually `gh auth login` or
  `gh auth refresh` for SSO organizations). Do not rewrite the script to work around it.

## Good to know

- Commits are counted on each repository's default branch. Hours use the computer's time zone.
- Organization repositories count when the `gh` login can read them.
- With private contributions hidden on the user's profile, the script adds private commits
  back (with `--private`) or takes them out (without it), so the calendar matches the choice.
