# Coverage of v0.8.0

v0.8.0 is the 0.1.3 test build under a new number.

## Translation
| Part | Done | Left |
|---|---|---|
| Prologue, shared texts (01) | 42 of 43 | blank row |
| Case 0 (02) | 6,031 of 6,034 | blank rows |
| Case 1 (03) | 6,409 of 6,412 | blank rows |
| Case 2 (04) | 5,669 of 5,672 | blank rows |
| Case 3 (05) | 4,303 of 4,305 | blank rows |
| Final Case (06) | 5,991 of 5,993 | blank rows |
| Ranko's case (08) | 3,321 of 3,324 | blank rows |
| D.K.'s case (09) | 2,349 of 2,351 | blank rows |
| Texts inside story codes (titles, credits, questions) | 281 of 281 | |
| Keywords | 423 of 423 | |
| Deduction notes and sentences | 730 of 731 | 06.n53 is garbage bytes in the original |
| Branch trees | 1,720 of 1,720 | |
| Database (200 titles, 200 texts) | 400 of 400 | |
| Program texts | 597 of 597 | |
| Pictures with interface text | all that were found | title logo kept |
| Lettering inside illustrations | 45 pictures | small or hidden lettering, listed in `translation_notes.md` |

The story, keyword, tree, title, database and program texts were read back out of the patched image: no Japanese is left in them.
What stays in Japanese on purpose is listed in `translation_notes.md`.

## Play test of v0.1.0 (PPSSPP, headless, muted)
| What | How far |
|---|---|
| Cold boot, notices, title, new game, save, load after a restart | seen |
| Case select, details, main menus, options, key settings, name entry | seen |
| Branch tree, deduction board, notes, keyword picker, history | seen |
| Database shelf | seen; 2 of 200 entries opened, the others only measured by program |
| Sound Archive | first page seen |
| Result sheet | Case 0 and D.K.'s case |
| Staff credits | seen completely |
| Case 0 | self-play, 40 min; one ending |
| Case 1 | self-play, 40 + 18 min |
| Case 2 | self-play, 40 + 18 min |
| Case 3 | self-play to the end of the case |
| Final Case | self-play, 40 min; last scene and credits |
| Ranko's case | self-play, 30 min |
| D.K.'s case | self-play, 30 min, several times through |

Self-play means: a program reads on and picks choices at random, at raised speed. It looks for crashes, and sample pictures were looked at.
No crash was found. The cases were played with preview images that put a case in the place of Case 0.

## Playtest of v0.1.1 to v0.1.3 (2026-12-29)
Report and screenshots: `work/playtests/hayarigami3-20261229-0815/`.
| What | How far |
|---|---|
| Translated illustrations | all 45 shown by the game's own renderer; most also seen in the story |
| Case 0 | from a new game, three runs with random choices; two bad endings, one of them up to the result sheet and the save |
| D.K.'s case, Final Case | from the start to a class D result sheet and the save |
| Minigame | every rules page; matches need a second PSP |
| Menus | title, load, options, key settings, sound, case select, details, branch tree, backlog, submenu, database shelf |
| Defects | four found (B01 to B04), see the report |

No crash was found. Cases 1, 2, 3 and Ranko's case were not played again after v0.1.0; only pictures and a few texts changed since.

## Not tested
* A real PSP.
* Every route and every ending. Nobody has read the whole game on screen from start to end.
* Matches of the minigame, and its network messages in use.
* The flashback in Case 0 with pages of up to nine lines (02.21601.116-.122, .143, .144): the length follows the original.
