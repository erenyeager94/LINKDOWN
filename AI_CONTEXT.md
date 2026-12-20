# LINKDOWN — AI Project Context & Developer Guide

> **Purpose:** This document gives an AI coding assistant or human contributor the context needed to understand, inspect, maintain, and improve the LINKDOWN project.
>
> **Repository:** https://github.com/erenyeager94/LINKDOWN  
> **Owner:** `erenyeager94`  
> **Primary branch:** `main`  
> **Main application file:** `LINKDOWN.py`  
> **Project type:** Python desktop application for Windows

---

## 1. Project at a glance

**LINKDOWN** is a Python-based Windows desktop application for managing supported media downloads. The project README describes a custom dark interface with neon-red accents and a HUD-inspired layout.

The documented technology stack includes:

- Python
- PyQt6
- `yt-dlp`
- Optional FFmpeg for merging separate audio/video streams
- PyInstaller for packaging a Windows build

**Important verification note:** This guide is based on the repository's published README and visible repository file list. An AI assistant must inspect `LINKDOWN.py` and the current dependency files before making claims about implementation details. A feature mentioned in documentation is not automatically proof that the current source code implements it correctly.

## 2. Repository links

- **Repository:** https://github.com/erenyeager94/LINKDOWN
- **Main source:** https://github.com/erenyeager94/LINKDOWN/blob/main/LINKDOWN.py
- **README:** https://github.com/erenyeager94/LINKDOWN/blob/main/README.md
- **Dependencies:** https://github.com/erenyeager94/LINKDOWN/blob/main/requirements.txt
- **Latest source file (raw):** https://raw.githubusercontent.com/erenyeager94/LINKDOWN/main/LINKDOWN.py

Use the repository link to inspect the complete project. Use the raw source link when a tool needs the plain source text of `LINKDOWN.py`.

## 3. Documented functionality

The public README currently describes these capabilities:

| Area | Documented behavior |
|---|---|
| Media sources | Supported YouTube videos, Shorts, playlists and Mix/Radio lists; supported Instagram and Pinterest media; direct image, video and file URLs |
| Download modes | Video or audio-only |
| Quality | Automatic selection and maximum-height options up to 2160p |
| Progress | Progress, speed and estimated time remaining when available |
| Controls | Pause/stop controls; direct-file resume when the server supports it |
| Workspace | Output-folder selection, file browsing, activity logs and a speed graph |
| Interface | Dark HUD-inspired layout with neon-red accents |
| Media processing | Optional FFmpeg support for merging separate audio and video streams |

These are **README-documented features**. Before changing or expanding them, inspect the implementation and test the relevant behavior.

Availability may depend on the source website, URL, region, account permissions, installed extractor version, and external service changes.

## 4. Current repository layout

The repository's visible top-level files have included:

```text
LINKDOWN/
├── .gitignore
├── LINKDOWN.py
├── README.md
├── requirements.txt
└── docs/
    └── screenshots/
        ├── screenshots-1.png
        ├── screenshots-2.png
        ├── screenshots-3.png
        ├── screenshots-4.png
        └── screenshots-5.png
```

The `docs/screenshots/` entries above are the intended local screenshot paths from the project workflow. Confirm that the folder and all five files have actually been committed and pushed before relying on them in a public README.

Do not invent modules, packages, tests, configuration files, or folders that are not present. Re-check the repository tree before editing this section.

## 5. Windows development setup

The project is intended for Windows 10 or later.

### Clone the repository

```powershell
git clone https://github.com/erenyeager94/LINKDOWN.git
cd LINKDOWN
```

### Create and activate a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell activation is unavailable, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### Inspect and install dependencies

First inspect `requirements.txt`. It may contain packages unrelated to this application if it was generated from a general Python environment.

If it is confirmed to contain only the project's required dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Otherwise, install only the dependencies confirmed by the source imports and project configuration. The README identifies PyQt6 and `yt-dlp` as core packages:

```powershell
python -m pip install --upgrade pip
python -m pip install PyQt6 yt-dlp
```

### Run the application

```powershell
python LINKDOWN.py
```

Run commands from the repository root, where `LINKDOWN.py` is located.

## 6. Optional FFmpeg

The README describes FFmpeg as optional and useful when separate audio and video streams need to be merged.

Before changing FFmpeg detection or packaging:

1. Inspect how `LINKDOWN.py` locates and invokes FFmpeg.
2. Confirm whether the application expects FFmpeg on `PATH`, beside the executable, or in another location.
3. Handle a missing FFmpeg installation with a clear user-facing message.
4. Do not silently claim that merging is available when FFmpeg is missing.

## 7. Windows packaging

The README documents a PyInstaller one-folder build as a starting point:

```powershell
python -m pip install pyinstaller
pyinstaller --noconfirm --clean --windowed --onedir --name LINKDOWN --collect-all yt_dlp LINKDOWN.py
```

Expected output is normally under:

```text
dist/
└── LINKDOWN/
    ├── LINKDOWN.exe
    └── supporting files...
```

This command is a starting point, not a guarantee that every resource is bundled. Inspect the code for icons, fonts, images, FFmpeg expectations, and other runtime assets. Test the packaged application on a clean Windows environment before distributing it.

## 8. Instructions for AI coding assistants

When an AI assistant is asked to work on LINKDOWN, it should follow these rules:

1. **Read before editing.** Inspect `LINKDOWN.py`, `requirements.txt`, `.gitignore`, and `README.md` before proposing code changes.
2. **Understand the existing architecture.** Identify the GUI, worker threads, download logic, signals/slots, file handling, and external-process calls from the actual source. Do not assume their names or structure.
3. **Preserve working behavior.** Make the smallest coherent change that solves the requested problem. Avoid unnecessary rewrites.
4. **Return complete replacements when requested.** If the owner asks for a complete file, provide the full updated file, not disconnected snippets or unexplained patches.
5. **Explain exact file placement.** State which file to replace or where a new file belongs.
6. **Use Windows-friendly commands.** Prefer PowerShell commands and quote paths that may contain spaces.
7. **Check dependencies carefully.** Do not add packages unless needed. Update dependency documentation when dependencies genuinely change.
8. **Handle errors visibly.** Use clear user-facing messages and useful logs. Avoid swallowing exceptions silently.
9. **Protect responsiveness.** Do not run long downloads or blocking network/file operations on the GUI thread. Follow the existing worker-thread design after verifying it.
10. **Keep the interface consistent.** Preserve the established dark, neon-red visual direction unless the owner explicitly requests a redesign.
11. **Test the change.** Provide the exact commands and a short manual test checklist. Do not claim tests passed unless they were actually run.
12. **Update documentation.** If behavior, dependencies, setup, screenshots, or build steps change, update the relevant Markdown documentation.
13. **Do not invent results.** Clearly distinguish verified behavior, README claims, assumptions, and untested suggestions.

### Suggested first instruction to an AI

Copy this prompt along with the repository link:

> You are helping me maintain LINKDOWN, a Python/PyQt6 Windows desktop application. First inspect the full public repository, especially `LINKDOWN.py`, `requirements.txt`, `.gitignore`, and `README.md`. Read `AI_CONTEXT.md` for project rules. Explain the existing architecture and identify the exact files relevant to my requested change before editing. Preserve existing working features and the dark/neon-red UI. Do not invent functions, modules, test results, or capabilities. Give Windows PowerShell commands and, when I request complete code, provide the complete updated file.

## 9. Safety, privacy, and responsible use

- Only download content that you own, have permission to download, or are otherwise legally entitled to save.
- Respect copyright, privacy, website terms, and access restrictions.
- LINKDOWN does not grant permission to download content from any platform.
- Never commit passwords, API keys, access tokens, `.env` files, `cookies.txt`, browser cookie databases, or private session data.
- Do not publish private download history or personal files.
- If a secret is accidentally pushed to a public repository, revoke or rotate it. Removing it in a later commit does not erase it from Git history.
- Do not add features intended to bypass authentication, paywalls, access controls, or platform restrictions.

## 10. Troubleshooting starting points

### `yt-dlp` is missing

Install or update it in the same Python environment used to run LINKDOWN:

```powershell
python -m pip install --upgrade yt-dlp
```

### Audio and video do not merge

Check whether FFmpeg is installed and whether the application can locate it. Inspect the application log and the actual FFmpeg invocation before changing code.

### A supported URL does not work

Update `yt-dlp`, verify that the URL is supported by the installed extractor version, and check whether the source requires permissions or account access. Do not attempt to bypass access controls.

### The packaged EXE cannot find a resource

Inspect PyInstaller output and the code's resource paths. Test the one-folder build on a clean Windows environment and include only resources the application is permitted to redistribute.

## 11. Contribution and change checklist

Before considering a change complete:

- [ ] The requested behavior is implemented in the correct existing file.
- [ ] Existing features still work.
- [ ] GUI operations remain responsive.
- [ ] Errors are handled with clear messages.
- [ ] No secrets, cookies, tokens, or private files are included.
- [ ] Dependencies are accurate and documented.
- [ ] README and screenshots are updated if needed.
- [ ] The app has been tested, or untested areas are clearly identified.
- [ ] The final response lists changed files and exact run/test commands.

## 12. Project status and limitations

This guide is a companion document, not a substitute for source-code review. The actual implementation is authoritative. Features, dependencies, screenshots, and build behavior can change as the repository evolves.

If the repository is updated, revise this document so it remains consistent with the code.

---

**LINKDOWN — Windows Media Downloader**  
Repository: https://github.com/erenyeager94/LINKDOWN
