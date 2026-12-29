# Data formats

Source image: Hayarigami 3 - Keishichou Kaii Jiken File (Japan) [PSP], ULJS-00204, version 1.01,
360,153,088 bytes, SHA1 `3af9ab0442d7c4c2b0956eb2b920f66cafedb79d`. It is never written to.

## Archives
`START.DAT`, `DATA02.DAT` ... are NISPACK archives (`tools/isolib.py`: `pack`, `patch`). Members keep their names;
a member may change its size. Files that outgrow their place in the image are appended and the directory record is updated.

| Case | File number |
|---|---|
| Prologue and common events | 01 (in START.DAT) |
| Case 0 | 02 |
| Cases 1, 2, 3 | 03, 04, 05 |
| Final case | 06 |
| Extra cases | 08, 09 |

## Text
| Where | Encoding | Notes |
|---|---|---|
| `NN_Story.dat` | Shift-JIS, every byte inverted | opcodes below |
| `NN_Keyword.dat` | Shift-JIS | names of the green keywords, re-laid on import |
| `NN_Tree.dat` | Shift-JIS | fixed fields: title 32 bytes, prompt and 3 choices 64 bytes each |
| `NN_Logic` data | inverted | notes (lines with NUL between), options of 50 bytes with 46 for text |
| `OccultFile.dat` | see `tools/containers.py` | 200 entries, title and body |
| EBOOT | Shift-JIS; system dialogs UTF-8 | same address, room up to the next string |

Some EBOOT strings have colour values right before the text in the same record. `tools/eboot_import.py` keeps those bytes.

### Story opcodes used by the tools
| Opcode | Meaning |
|---|---|
| 0001 / 0002 | event start (number) / event end |
| 0003 / 0004 | page start (x, y, page) / page end |
| 00CC / 00CA | click or new line / wait |
| 00D0, 00D1 | furigana |
| 00D5 | player name |
| 00D6 | x offset of a line |
| 00D9 | button icon, about 36 px |
| 0065 | jump to event |
| 0074 / 0075 | choice start / end |
| 0579, 057A, 057B | free string (30 bytes at most), its colour, its position |
| 051E | save and confirm prompts |
| 03E9 | name entry |
| 07D1 | keyword name, drawn green in brackets, 24 px wider than the text |
| 07D8 | load the deduction data (first event of a case) |
| 07D5, 07DB | deduction question and the keywords it accepts |
| 07DD | database link; the pop-up shows the title from `OccultFile.dat` |

## Animation files `anmNNNN.dat`
u32 count, then from 0x10 the blocks: u32 size, u32 id, 8 x u16 counts (2 = palettes, 3 = textures, 4 = parts), 9 x u32 offsets.
Palette: u32 offset, u16 colours. Texture: u32 offset, u16 width, u16 height, u8 bits, x, y, swizzled. Part: u16 texture, palette, .., x, y, w, h.
anm1700 = result sheet, anm1005 = notice at the start, anm3030 = LOUNGE, anm5000 = VIDEO, anm9900 = digits of the courage counter.

## Marks in the translation files
| Mark | Meaning |
|---|---|
| `<w>` / `<br>` | wait for a button / forced line break |
| `<c>` at the start | centre every line of the page |
| `␣` | fixed space, for the two title pages that are indented by hand |
| `{1}` | code of the original at this place (voice, timing, keyword); every number once |
| `{S}` / `{G}` | surname / given name of the player |
| `~` at the start, for `put.py` only | typewriter page: the codes are spread evenly over the letters |

## Page geometry
Choices start at x = 74: 385 px at most, about 340 px with an "End" or "OK" mark.
444 px usable, 4 lines, about 49 letters a line. Tutorials: 370 px. Mail and message-board pages have up to 9 lines.
Pop-up title: 200 px. Branch chart, drawn at 90 %: title 200 px, prompt and choices 385 px.

## Files the build writes
`python tools/build.py` prints problems and the number of translated rows. Rows without English stay Japanese.
The five-to-nine-line pages it lists in event 21601 and the tutorials 28002.1 and 28002.2 are as long in the original.

Pages `FULL` and `LONG` in `tools/story.py` are longer than four lines on purpose, as in the original.
