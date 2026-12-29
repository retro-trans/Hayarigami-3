# Notes for real hardware

The patch was tested only in PPSSPP (headless). Nothing uses emulator features. These are the points to check on a PSP:

| Change | Why it should work | What to watch |
|---|---|---|
| `EBOOT.BIN` is a decrypted ELF, not a signed one | usual for PSP translations | needs custom firmware; official firmware will not start it |
| Code patches at fixed addresses (`tools/patch_code.py`) | the program always loads at 0x08804000; each patch checks the original instruction first | text on every screen |
| Helper at 0x88043d4, over an unused library wrapper | `patch_code.apply` stops if any call reaches it; `find_cave.py` found no pointer to it | file access errors would point here |
| Name "Kirisaki" at 0x890e6bc, pointer at 0x890a398 | unused end of a help text slot | the name in the minigame |
| Surname and given name 8 letters instead of 5 | the save record has room for them (checked by saving and loading) | saves made with the Japanese game have not been tried |
| Dialog language 1 (English) at four places | documented value of the system call | button names in save and network dialogs |
| Files that grew sit at the end of the image (395 MB; a UMD holds 1.8 GB) | directory and volume size are updated | loading times and voices when a case starts |
| Archives keep their format; START.DAT grew by 32 KB, the case files by 20 to 76 KB | the game asks for no extra memory (no MEMSIZE in PARAM.SFO), so the emulator should give it the standard 24 MB; every case loads and plays | the free memory was not measured: a crash when a case starts would mean too little of it |
| 45 pictures replaced (v0.1.1) | same size, pixel format and place in their archives as the originals; palettes unchanged | nothing special |

Timing of typewriter pages and voices was not changed.
