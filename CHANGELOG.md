# Changelog

## v0.8.0 (2026-12-29)
First public release. The game is the same as the 0.1.3 test build, under a new number.

## v0.1.3 (2026-12-29)
Local build, not released.
* Backlog: the label "Resume" ran off the right edge of the screen; it now reads "Close" (B04).
* For the repository, no change to the game: `setup.py` prepares a fresh clone, `show.py` prints Japanese and English side by side,
  `eboot_text.py` also exports the system dialogs. README and licenses added.

## v0.1.2 (2026-12-29)
Fixes from the playtest of v0.1.1. Local build, not released.
* Minigame rules: 22 pages no longer break their lines far too early (B01).
* Message board picture in Case 0: the text sits higher, clear of the message window (B02).
* The "Da-ru-ma-san-ga-ko-ron-da" chant in Case 0 is spaced evenly (B03).

## v0.1.1 (2026-12-29)
English lettering inside the illustrations. Local build, not released.
* 31 close-ups (letters, newspapers, cards, forms, lists, web pages) and the signs in 14 backgrounds, day and night versions.
* 43 were redrawn with Codex from the original pictures; only the lettering was taken over, the rest of each picture is the original.
  The two message board pictures (ci0160, ci0161) were set with the fonts of the project, because Codex declined them.

## v0.1.0 (2026-12-29)
First complete English build (PSP, ULJS-00204). Local build, not released.

**Text**
* All story text of the prologue, Case 0, Cases 1 to 3, the Final Case, Ranko's case and D.K.'s case, with all choices and endings.
* Keywords, deduction boards and notes, branch trees, 200 database entries, credits, menus, options, name entry, Sound Archive,
  system dialogs, and the rules and messages of the minigame "Mary of the Old Schoolhouse".
* Pictures with text: title menu, scenario select, case plates, options, result sheet, name plates, notice, minigame logo.

**Program**
* Proportional Latin fonts for all text (Noto Serif JP and Noto Sans JP, SIL Open Font License).
* Names can have 8 letters (was 5); name entry opens on the Latin page.
* The names in the staff credits are placed by their English widths.
* System dialogs ask the PSP for English buttons.

**Kept in Japanese on purpose**
* The title logo, and lettering inside illustrations (letters, newspapers, cards, web pages, signs).

**Where the English departs from the original** - see `docs/translation_notes.md`.

**Known limits**
* Not every route and ending was played. See `docs/coverage.md`.
* Tested in PPSSPP only, not on a real PSP. What could matter there is listed in `docs/hardware_notes.md`.
* The minigame needs a second player over a network; its matches were not played.
