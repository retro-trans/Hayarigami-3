# Debug tools

The emulator is this project's own headless PPSSPP in `work/emulator` (muted, no window). Every tool checks that the emulator
it talks to was started by this project. `HG_EMU=headless_2`, `headless_3` ... run side by side, each with its own memory stick.

| Tool | Use |
|---|---|
| `setup.py [EBOOT]` | prepares a fresh clone: unpacks the disc, exports the Japanese, copies the English files |
| `show.py CASE ROW N`, `show.py grep WORDS` | Japanese and English side by side |
| `emu.py start [iso]`, `stop` | start or stop the emulator |
| `go.py [steps]` | build, boot, walk to the prologue, then run the steps |
| `mkstate.py` | build, boot, walk to scenario select, save the state `select`. Run it again when EBOOT, START.DAT or OccultFile change |
| `scene.py EVENT [steps]` | start case 0 at an event; screenshots `s:name` go to `work/ui/shots` |
| `scene_jp.py EVENT [steps]` | the same with the Japanese game, to compare |
| `walk.py steps` | buttons, `t:down` (very short tap: one menu entry at `v100`), `v100` (speed), `x5:circle`, `w1.5` (wait), `s:name` (screenshot) |
| `dbg.py`, `trace.py`, `disasm.py`, `find_cave.py` | memory, breakpoints, registers, disassembly |
| `src.py`, `put.py`, `tree_fill.py`, `dup.py` | print a batch, merge English, fill the branch chart, find repeated rows |
| `at.py STATE steps` | run steps from a saved state; `HG_ISO=image` picks another image. Contact sheet: `work/ui/shots/_sheet_at.png` |
| `play.py --iso X --min N --seed S` | the game plays itself: reads, picks choices at random, logs `CRASH`; then `contact.py INSTANCE FIRST LAST` makes an overview |
| `HG_CASE=NN build.py work/emulator/scene_X.iso` | preview image that plays case file NN in the place of case 0; `HG_SCENE=EVENT` starts at an event. `HG_CASE=06 HG_SCENE=6001` starts at the staff credits; for that, make a fresh state first: `HG_EMU=headless_4 mkstate.py scene_X` (needs a memory stick without saves), because START.DAT is already in memory in an old state. The name must contain `scene_`; the file is padded so that saved states still find it |
| `ui_shots.py` | labelled screenshots with coordinates in `work/ui/screens` |
| `anm.py FILE`, `plates.py`, `txp.py`, `gfx.py` | pictures: animation files, name plates, textures, all English pictures |
| `art.py draw A+B`, `art.py out`, `art.py board` | lettering inside illustrations: ask Codex for a canvas of two pictures (`signs1`, `signs2`: four signs), take over the changed pixels, set the message board. `build.py` inserts what is in `work/art/en` |
| `HG_SCENE=gallery build.py work/emulator/scene_X.iso`, then `HG_EMU=X pictures.py OUTDIR` | test image that shows every translated picture in the game, and a comparison with the drawings |
| `art_view.py OUT.png NAMES` | original and English pictures side by side, the English ones read back out of the game's own format |
| `compare.py IMAGE` | lists every file and archive member that differs from the original disc |
| `natural.py IMAGE OUTDIR --min N` | cold boot, new game, name entry, then plays on; keeps a screenshot of every new layout |
| `tour.py IMAGE OUTDIR steps` | menu tour from a cold boot |
| `archive.py RUN BUILD < list` | adds screenshots to a playtest gallery |
| `package.py VERSION` | clean build, xdelta, checksum test. Keeps one image and ten patches. Publishes nothing |
| `strip_jp.py` | writes the `*.en.json` copies for git |
| `lint.py CASE` | names, numbers and quotes of every row against the Japanese |
| `containers.py check`, `story.py check` | unchanged import must be identical; tokens, widths, glyphs |

## Addresses (EBOOT is loaded at the fixed address 0x08804000; file offset = address - 0x08804000 + 0x54)
| Address | Meaning |
|---|---|
| 0x8acbcd0 / 0x8acbccc / 0x8acbefa | name entry: length limit, page shown, tab |
| 0x8a8ac74 | open Yes/No window: pointer, then +4, selection halfword at +0x16 (1 = Yes) |
| 0x8b2b108 | deduction data, 0 until opcode 07D8 has run |
| 0x885cb50, 0x885cd18, 0x885d23c, 0x885cf50 | string drawers and string width |
| 0x887d144 | draws the texts of the branch chart |
| 0x885cf50, 0x885d000 | width of a string, font A and font B |
| 0x886f564 | one line of a database entry |
| 0x8884e94 | one line of a note on the deduction board |
| 0x881aee0, 0x881bad4, 0x8888fb4, 0x88891f0 | language of the system dialogs |
| 0x885832c | copies the shown page into the description of a save |
| 0x88043d4 | our helper (unused library code before) |

## Limits
- A preview skips everything before the event: characters, music, collected keywords. The deduction screen then only offers
  "Leave this blank" and accepts no button. The Japanese game does the same in this situation.
- Only case 0 is unlocked in the state `select`.
- A saved state keeps the program of the build it was made with. After a change to EBOOT, remake it with `mkstate.py`, or write the
  new code into memory with `dbg.write` before it runs.
- In the main menu look at the cursor before pressing circle: the number of entries changes, and Delete Data asks only once.
- A tap on the direction pad moves a menu two entries at the usual test speed.
- There is no hot reload: a changed text needs a build (6 seconds) and a restart.
