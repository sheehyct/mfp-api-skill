# mfp-api: an unofficial Claude Code skill for the MyFundedPerps API

A skill that makes Claude Code answer MyFundedPerps (MFP) API questions from
MFP's own documentation instead of from memory: hosts and key prefixes, access
levels, idempotent writes, the error envelope, the GET budgets and what to do
after a `429`, the account stream, the market data stream and the MCP server.
Every rule in it names the documentation page and heading it comes from.

## Is this what you need?

- You are writing a bot, a script or an app against MFP's API: yes.
- You only want an assistant to read or act on your account and are not writing
  code: use MFP's own hosted MCP server instead
  (https://docs.myfundedperpetuals.com/mcp-server). This skill does not connect to
  your account and the MCP server does not teach an assistant the API's rules; the
  two do different jobs.

## Notice

- This is UNOFFICIAL. It is not affiliated with, endorsed by, or reviewed by
  MyFundedPerps.
- MFP's site is the authority: https://docs.myfundedperpetuals.com . Where this
  skill and MFP's site disagree, MFP's site is right.
- The rules were verified against MFP's public documentation as it stood on
  2026-12-30, and only as of that date. MFP says its developer API is in beta and
  can change at any time.
- Keeping it current is your responsibility. See "Refresh" below.
- It is a reading aid. It is not trading advice, and it does not replace MFP's
  Trading Rules or Terms of Use.
- It sends nothing to MFP's API and needs no API key. Never put a key in this
  folder.

## What is in the folder

| File | What it is |
| - | - |
| `SKILL.md` | The skill: what Claude checks before answering, the rules with their sources, a file map |
| `OPEN_QUESTIONS.md` | Things MFP's docs do not say, written as questions |
| `refresh_docs.py` | Fetches MFP's public documentation pages into `ref/` and compares them with `VERIFIED.json` |
| `sources.txt` | The list of pages the script fetches |
| `VERIFIED.json` | The SHA-256 of each page on the day the rules were verified, and that date |

MFP's pages themselves are not included. The script downloads them to your
machine, into `ref/`, so you always read MFP's current text and not a copy
someone else made.

## Install

1. Put this folder at `~/.claude/skills/mfp-api/` (on Windows:
   `%USERPROFILE%\.claude\skills\mfp-api\`). The folder must contain `SKILL.md`.
   With git:

   ```
   git clone https://github.com/sheehyct/mfp-api-skill ~/.claude/skills/mfp-api
   ```

   Or download the repository as a ZIP and copy its files there.
2. In that folder, run:

   ```
   python refresh_docs.py
   ```

   Python 3.8 or later, standard library only. It contacts
   `docs.myfundedperpetuals.com` and nothing else.
3. Start a new Claude Code session. Ask an MFP API question, or type
   `/mfp-api`.

## What the script writes

- `ref/<page>`: each documentation page, byte for byte.
- `ref/_FETCHED.txt`: when the run happened and one `OK` or `FAIL` line per page.
- `ref/_CHANGED.txt`: the pages that are not the ones the rules were verified
  against. Empty means none.
  - `CHANGED`: MFP has edited the page since the rules were verified.
  - `NEW`: a page you added to `sources.txt` that has no verified hash.
  - `MISSING`: the page could not be fetched and there is no older copy.
  - `STALE`: the fetch failed, so an older copy is in `ref/`.

Exit code 0 means every page was fetched and none changed; 1 means a download
failed; 2 means `_CHANGED.txt` lists something.

## Refresh

Run `python refresh_docs.py` again whenever the pages are more than 14 days old,
and before relying on anything about limits or required fields. The skill tells
Claude to do the same.

Expect `_CHANGED.txt` to fill up over time: MFP edits its docs often. A listed
page does not mean the rule is wrong. It means nobody has checked the rule
against the new text. When that happens the skill tells Claude to say so and to
answer from the page itself.

To bring the skill up to date yourself:

1. For each page in `ref/_CHANGED.txt`, re-read the rules in `SKILL.md` that cite
   it against the new page. Correct or delete what no longer matches. Quote
   MFP's wording for limits, headers, retry and backoff. Do the same for
   `OPEN_QUESTIONS.md`: MFP may have answered one.
2. Change the verification date in `SKILL.md` to the day you did this.
3. Run `python refresh_docs.py --accept`. It rewrites `VERIFIED.json` with the
   hashes of the pages you just checked.

Rules you add from your own testing are yours: mark them as such, with a date,
and keep them apart from the rules that cite MFP's pages.

## Problems

If something here is wrong against MFP's current documentation, MFP's
documentation wins. Fix your copy as described above, and please open an issue
or a pull request on this repository naming the page and heading, so the next
reader gets the correction too.

## License

MIT for this repository's own text and script (see `LICENSE`). The short
passages quoted from MyFundedPerps' documentation remain MyFundedPerps', are
quoted with their source for reference, and will be removed on MFP's request.
