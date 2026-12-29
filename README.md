# Hayarigami 3: Keishichou Kaii Jiken File — translation project

An English translation of **Hayarigami 3: Keishichou Kaii Jiken File** (PSP, Nippon Ichi Software, 2009), and the tools it is built with.
It supports the original Japanese release, **ULJS-00204**, version 1.01.

## Contribute

The whole game is translated, but no human has proofread it yet, and only part of it has been played in English.
To help with proofreading, playtesting or bug reports, on this project or the next one, please join the Discord:

**[discord.gg/nZBZfTDfCP](https://discord.gg/nZBZfTDfCP)**

The parts that most need a player are listed under [Status](#status).

## Play it

The latest release is **[v0.8.0](https://github.com/retro-trans/Hayarigami-3/releases/tag/v0.8.0)**, the first public version. It covers:

- The full story: prologue, Cases 0 to 3, the Final Case, Ranko's case and D.K.'s case, with all choices and endings.
- Keywords, deduction boards, branch trees, all 200 database entries, menus, options, credits, and the rules and messages of the minigame.
- Text in pictures: title menu, case plates and result sheet, and the lettering in 45 illustrations (letters, newspapers, cards, signs).
- Proportional English fonts, and names of up to 8 letters.

The title logo and a few small or cut-off notices in the pictures stay in Japanese. The voices are unchanged.

This is a horror game about murder and suicide. A few detailed descriptions of killing methods are toned down in the English; the plot and
every clue are kept. [docs/translation_notes.md](docs/translation_notes.md) lists each place.

### Apply

Open [Retro Trans](https://github.com/retro-trans/retro-trans-tools/releases/latest), click **Refresh catalog**, choose **Automatic**, select
your clean Japanese ISO, and patch to **Latest**. For manual installation, use the full patch below.

| Platform | Edition | Required input | Patch |
| --- | --- | --- | --- |
| PSP | Original (ULJS-00204, version 1.01) | Japanese disc as a plain `.iso` | [Hayarigami-3-English-v0.8.0.xdelta](https://github.com/retro-trans/Hayarigami-3/releases/download/v0.8.0/Hayarigami-3-English-v0.8.0.xdelta) |

Your `.iso` must match these values. Convert a `.cso` to `.iso` first.

| | |
| --- | --- |
| Size | 360,153,088 bytes |
| SHA-1 | `3af9ab0442d7c4c2b0956eb2b920f66cafedb79d` |

Use Delta Patcher, or xdelta3 on the command line:

    xdelta3 -d -s "Hayarigami 3 (Japan).iso" Hayarigami-3-English-v0.8.0.xdelta "Hayarigami 3 (English v0.8.0).iso"

The result must have the SHA-1 `6a2a3101b40ba3702febf513f7efd07f4468ef5e`.

**Start the patched game from a cold boot.** Emulator save states from another build keep the old program in memory. Saves made with the
Japanese version have not been tested. A real PSP needs custom firmware, and the patch has not been tried on one
([docs/hardware_notes.md](docs/hardware_notes.md)).

## Check the translation

After the setup [below](#translate-it), these show the Japanese beside our English and check the files:

```sh
python tools/show.py 02 20001.0 20       # 20 rows of Case 0, starting at a row
python tools/show.py grep "Kirisaki"     # search the English story
python tools/story.py check 02           # control codes and line widths of Case 0
python tools/lint.py 02                  # names, numbers and quotes against the Japanese
```

The English is stored by its position in the game. The Japanese script is not in this repository.

## Translate it

You need the Japanese `.iso` and the decrypted program from it. To get the program, turn on the option to dump the decrypted
EBOOT.BIN in the developer tools of PPSSPP, start the Japanese game once, and take `PSP/SYSTEM/DUMP/ULJS00204_EBOOT.BIN` from the memory
stick folder.

Put the `.iso` in this folder. Its name must contain `(Japan)`. Then:

```sh
python tools/setup.py path/to/ULJS00204_EBOOT.BIN    # unpack the disc, export the Japanese, copy the English
#   edit work/translation/en/*.json
python tools/story.py check                          # control codes and line widths
python tools/build.py                                # build work/output/test.iso
python tools/compare.py work/output/test.iso         # list what differs from the original disc
python tools/strip_jp.py                             # write the *.en.json copies that belong in git
```

The marks in the text files and the space each kind of text has are explained in [docs/formats.md](docs/formats.md#marks-in-the-translation-files).

**One difference to the finished patch:** the redrawn illustrations contain game artwork, so they are not in this repository. A build from
here has the original Japanese lettering in 43 of the 45 illustrations. Their English wording is in
[work/art/texts.json](work/art/texts.json), and [tools/art.py](tools/art.py) is the tool that inserts them.

## What is here

| Path | Contents |
| --- | --- |
| [work/translation/en/](work/translation/en) | the English translation, one file per case and kind of text |
| [work/glossary/](work/glossary) | names and terms |
| [work/ui/](work/ui) | labelled screenshots and coordinates of the interface |
| [work/art/texts.json](work/art/texts.json) | the English wording of the lettering in illustrations |
| [tools/](tools) | setup, build, checking, patch and playtest tools |
| [docs/formats.md](docs/formats.md) | how the archives, scripts and pictures work, and the limits of each text |
| [docs/translation_notes.md](docs/translation_notes.md) | choices, corrections, uncertain readings, what stays in Japanese |
| [docs/debug_tools.md](docs/debug_tools.md) | every tool, and shortcuts for testing scenes |
| [docs/coverage.md](docs/coverage.md) | what is translated and what has been tested |
| [docs/hardware_notes.md](docs/hardware_notes.md) | points to check on a real PSP |
| [BASE_RULES.md](BASE_RULES.md), [debug_tools_guide.md](debug_tools_guide.md), [AGENTS.md](AGENTS.md) | general rules for a project like this |
| [CHANGELOG.md](CHANGELOG.md) | every version and what changed |
| [LICENSE.md](LICENSE.md) | what you may do with the tools and the translation |

## Using these tools

You need Python 3.8 or newer:

```sh
pip install numpy pillow capstone keystone-engine
```

The tools read the disc image and never change it. Everything they write goes to `work/`. `package.py`, which makes the xdelta patch, also
needs [retro-trans-tools](https://github.com/retro-trans/retro-trans-tools) in a folder next to this one. The playtest tools (`emu.py`,
`scene.py`, `natural.py` and others) need a headless PPSSPP in `work/emulator/headless`, and `art.py draw` needs the Codex command line
tool. You need none of these to build.

## Do not sell this

This patch is free. Do not sell it, and do not sell anything made with it: no pre-patched discs or images, no loaded memory cards or
consoles, no paywalled downloads.

You are welcome to fork it, fix it, or translate it into another language, for noncommercial use and with credit. The tools are under
[PolyForm Noncommercial 1.0.0](LICENSE-TOOLS.md). The English text, docs and patches are under [CC BY-NC 4.0](LICENSE-TEXT.txt).
[LICENSE.md](LICENSE.md) says what each one covers.

It is an unofficial fan translation of a game owned by Nippon Ichi Software. This repository has no disc image and no Japanese script. You
need your own copy of the game.

## Credits

| Role | |
| --- | --- |
| Project lead | pow |

Translation, tools and reverse engineering were done with Claude (Anthropic), directed by pow. The lettering in most illustrations was
redrawn with Codex (OpenAI). The translation is machine-produced and has not been proofread by a human yet.

Fonts, both under the SIL Open Font License 1.1: [Noto Sans JP](tools/fonts/OFL-NotoSansJP.txt) and
[Noto Serif JP](tools/fonts/OFL-NotoSerifJP.txt).

## Status

| | |
| --- | --- |
| Translation | complete: 34,115 of 34,134 story rows (the rest are blank), 597 program texts, 200 database entries, 423 keywords |
| Human proofreading | not started |
| Playtesting | partial, in PPSSPP only |

**Played in English:** Case 0, D.K.'s case and the Final Case from the start to a bad result, by a script that picks choices at random; the
menus that can be reached; all rules pages of the minigame; every translated illustration. No crash was found. Cases 1 to 3 and Ranko's
case were played the same way in an earlier test build (0.1.0), not all of them to the end.

**Not played yet:** good endings and most routes, matches of the minigame (they need a second PSP), and anything on a real console. Nobody
has read the whole game on screen.

[docs/coverage.md](docs/coverage.md) has the details. [CHANGELOG.md](CHANGELOG.md) lists every version.
