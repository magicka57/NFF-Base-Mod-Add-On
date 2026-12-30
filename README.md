# NFF More Home Bases

An add-on for [Nether's Follower Framework](https://www.nexusmods.com/skyrimspecialedition/mods/55653) (NFF) for Skyrim SE/AE. It raises NFF's limit of 20 home bases to 60, using NFF's own menus.

Requires **NFF 2.8.6b**, by Netherworks, and everything NFF requires.

## This repository contains no NFF files

It holds only the changes, and tools that apply them to your own copy of NFF. To play, use the released mod. Please don't commit built files here: they contain NFF content, which its author does not allow on other sites. `.gitignore` already blocks them.

## What it changes

- **Plugin** (`nwsFF_MoreHomeBases.esp`, ESL-flagged): adds home, work and relax markers and AI packages for the new bases, copied from the way NFF handles bases 11 to 20.
- **Home script:** grows the base lists on first load and keeps existing bases.
- **Follower menu script:** "Set Home Base" lists only the bases you have set up.
- **Storage script:** the Player Chest check covers every base.

There is no DLL and nothing runs constantly in the background.

## Build

You need Python 3, the Creation Kit, Skyrim's script sources (`Data\Scripts.zip`, extracted), SKSE64's script sources, and the NFF 2.8.6b download, extracted.

1. `python build.py "C:\Path\To\Extracted NFF"`
2. Copy `config.example.bat` to `config.bat` and set your paths.
3. Run `compile.bat`.

The finished mod is in `build\mod`. Use `--bases` to choose another total, up to 128. 60 is recommended: 128 sits at the limits of faction ranks and SkyUI menus.

Never install or compile the files in `compile-only-stubs`. They are empty stand-ins that let the compiler run without the sources of SkyUI, UILib, PapyrusUtil, ConsoleUtil and Interesting NPCs.

## Install

Place it after NFF, both for files and in the plugin order. Back up your save first.

## Uninstall

Your save remembers the higher limit, so follow this order:

1. Move everyone out of bases 21 and up, then save and quit.
2. Disable only `nwsFF_MoreHomeBases.esp`. Keep the scripts installed.
3. Load the save, wait about a minute, and check that the base list is back to 20.
4. Save to a new slot, quit, then remove the mod.

## Compatibility

- Developed on Skyrim 1.6.1170. Other SE/AE versions should work but are untested.
- Conflicts with mods that change the same three NFF scripts or the `nwsFollowerHomeBase` quest.
- Made for NFF 2.8.6b only. Do not update NFF with this installed.
- Do not add or remove the ESL flag during a playthrough.

## Credits

- **Netherworks**, for Nether's Follower Framework and permission to make this add-on for private use (only shared on Nexus if allowed).
- Code written with the help of AI (Claude).
