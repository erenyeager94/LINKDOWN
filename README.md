<!--
  LINKDOWN — Main Project Documentation
  Keep project information, screenshots, setup, build and release notes in this file.
-->

<div align="center">

# 🔻 LINKDOWN

### MEDIA DOWNLOADER · WINDOWS DESKTOP

**One focused workspace. Multiple supported media sources.**

A dark HUD-inspired desktop downloader built with Python, PyQt6 and yt-dlp.

<br>

[![Windows](https://img.shields.io/badge/OS-Windows%2010%2B-111827?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?style=for-the-badge)](https://pypi.org/project/PyQt6/)
[![yt-dlp](https://img.shields.io/badge/Engine-yt--dlp-8A2BE2?style=for-the-badge)](https://github.com/yt-dlp/yt-dlp)
[![Release](https://img.shields.io/github/v/release/erenyeager94/LINKDOWN?style=for-the-badge&color=B5121B)](https://github.com/erenyeager94/LINKDOWN/releases/latest)

<br>

[⬇️ Download for Windows](https://github.com/erenyeager94/LINKDOWN/releases/latest) ·
[📸 Screenshots](#-screenshots) ·
[✨ Features](#-features) ·
[🛠️ Setup](#-run-from-source) ·
[📦 Build](#-build-the-exe) ·
[❓ FAQ](#-troubleshooting)

</div>

---

## ⬇️ Download LINKDOWN

<div align="center">

### **LINKDOWN v1.0.0 — Windows**

Get the ready-to-run application. Python setup is not required for the packaged EXE.

[![Download LINKDOWN.exe](https://img.shields.io/badge/DOWNLOAD-LINKDOWN.exe-B5121B?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/erenyeager94/LINKDOWN/releases/latest)

**[Open Latest Release & Download LINKDOWN.exe](https://github.com/erenyeager94/LINKDOWN/releases/latest)**

</div>

1. Open the Latest Release page.
2. Under **Assets**, download `LINKDOWN.exe`.
3. Open the downloaded file on Windows.
4. Choose your options and output folder inside LINKDOWN.

> **Important:** GitHub's green **Code → Download ZIP** button downloads the source-code snapshot. It is not the compiled Windows application. To download the app, use the **Releases** link above.

---

## ✦ About the project

**LINKDOWN** is a Windows desktop media-downloader application created with **Python** and **PyQt6**. It combines URL input, download settings, progress information, activity logs and output-folder access in a custom dark interface with neon-red HUD styling.

The application uses **yt-dlp** for supported websites and its own handling for supported direct media links. Website compatibility can change over time and is not guaranteed for every URL, account, region or media format.

### Project highlights

- A custom desktop interface with a dark HUD-inspired look.
- Video and audio-only download modes where supported.
- Quality selection for supported video sources.
- Progress, transfer speed and estimated time when the source provides them.
- Download controls and activity messages.
- A selectable output folder.
- Optional FFmpeg integration for merging separate audio and video streams.
- A packaged Windows executable for easier sharing.

---

## 📸 Screenshots

<div align="center">

### Main application

<img src="docs/screenshots/screenshots-1.png" alt="LINKDOWN main application interface" width="900">

*LINKDOWN desktop interface*

</div>

| Download workspace | Application view |
|:---:|:---:|
| <img src="docs/screenshots/screenshots-2.png" alt="LINKDOWN screenshot 2" width="440"> | <img src="docs/screenshots/screenshots-3.png" alt="LINKDOWN screenshot 3" width="440"> |
| <img src="docs/screenshots/screenshots-4.png" alt="LINKDOWN screenshot 4" width="440"> | <img src="docs/screenshots/screenshots-5.png" alt="LINKDOWN screenshot 5" width="440"> |

---

## ✨ Features

| Feature | Details |
|---|---|
| **Supported sources** | Supported YouTube videos, Shorts and playlists; supported Instagram and Pinterest media; supported direct image, video and file URLs |
| **Download type** | Video or audio-only modes where available |
| **Video quality** | Automatic selection and maximum-height choices supported by the source |
| **Progress display** | Progress percentage, speed and ETA when available |
| **Download management** | Download controls, status messages and activity logs |
| **Output location** | Choose the folder where downloaded files are saved |
| **Direct downloads** | Handles supported direct media/file links; resume depends on server support |
| **FFmpeg support** | Optional FFmpeg detection for merging separate audio/video streams |
| **Interface** | Dark HUD-inspired panels, neon-red accents and a live speed display |

### Source compatibility notes

- A website may change its page structure or access rules, which can temporarily break extraction.
- Private, restricted, region-limited or login-protected content may not be available.
- Instagram posts may require authorised login cookies in some cases.
- Pinterest fallback extraction may not work for every pin.
- Available formats and quality depend on the source.
- LINKDOWN does not bypass access controls or grant permission to save someone else's content.

---

## 🧩 Technology stack

| Technology | Purpose |
|---|---|
| **Python** | Application logic |
| **PyQt6** | Desktop interface and UI components |
| **yt-dlp** | Supported website media extraction |
| **FFmpeg** | Optional media merging and processing |
| **QThread** | Background download work |
| **urllib / standard library** | URL and direct-file handling |
| **PyInstaller** | Windows executable packaging |

---

## 🖥️ System requirements

### Packaged Windows application

- Windows 10 or later.
- The downloaded `LINKDOWN.exe`.
- Internet connection for online downloads.
- FFmpeg only when a selected format/workflow needs media merging and it is not otherwise bundled or available.

### Running from source

- Windows 10 or later (other platforms are not the primary target).
- Python 3.x compatible with the installed PyQt6 release.
- PyQt6.
- yt-dlp.
- FFmpeg is optional.

---

## 🚀 Run from source

### 1. Clone the repository

```powershell
git clone https://github.com/erenyeager94/LINKDOWN.git
cd LINKDOWN
```

### 2. Create a virtual environment

```powershell
py -m venv .venv
```

### 3. Activate it

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```bat
.venv\Scripts\activate.bat
```

### 4. Install the core application packages

```powershell
python -m pip install --upgrade pip
python -m pip install PyQt6 yt-dlp
```

### 5. Start LINKDOWN

```powershell
python LINKDOWN.py
```

> **Dependency note:** The repository's `requirements.txt` currently contains a broader pinned Python environment, including packages used by other experiments/projects. For a clean LINKDOWN-only environment, install the core packages shown above. If you intentionally need the complete pinned environment, use `python -m pip install -r requirements.txt`.

---

## 📦 Build the Windows EXE

The project can be packaged with PyInstaller. The following command creates a **single-file** executable.

### 1. Install build tools

```powershell
python -m pip install --upgrade pip
python -m pip install PyQt6 yt-dlp pyinstaller
```

### 2. Confirm the project files

Keep these files in the project folder:

```text
LINKDOWN/
├── LINKDOWN.py
├── LINKDOWN.ico
├── README.md
├── requirements.txt
└── docs/
    └── screenshots/
```

The icon option assumes `LINKDOWN.ico` is present beside `LINKDOWN.py`. If you do not have the icon file, remove the `--icon="LINKDOWN.ico"` part of the command.

### 3. Build

```powershell
python -m PyInstaller --noconfirm --clean --onefile --windowed --name LINKDOWN --icon="LINKDOWN.ico" --collect-all yt_dlp LINKDOWN.py
```

### 4. Find the output

```text
dist/
└── LINKDOWN.exe
```

Share the generated `dist\LINKDOWN.exe` file. With `--onefile`, you do not need to send a separate PyInstaller `_internal` folder.

> **Packaging note:** PyInstaller one-file apps extract bundled components to a temporary location while running. Optional external programs such as FFmpeg may still need to be installed or placed where the application can detect them. Always test the EXE on another Windows PC before distributing it.

---

## 🎬 FFmpeg (optional)

FFmpeg can be useful when a selected format provides separate audio and video streams that need to be merged.

LINKDOWN checks whether FFmpeg is available on the system `PATH` or as an `ffmpeg.exe` beside the application runtime.

If a download cannot be merged:

1. Install FFmpeg from a trusted source.
2. Make sure `ffmpeg.exe` is available on your system `PATH`, or place it in a location LINKDOWN can detect.
3. Restart LINKDOWN and retry a permitted download.

Without FFmpeg, some formats may not be combined into one output file.

---

## 🍪 Cookies and account access

Some supported sources may require an authorised account session. The application may attempt to use a local `cookies.txt` file for certain workflows.

- Only use cookies from an account you own or are authorised to use.
- Never upload cookies, browser databases, passwords or session tokens to GitHub.
- Do not send your cookies file to other people.
- If a cookie or token is accidentally published, revoke the session and replace the exposed credential.

A cookies file is sensitive authentication data. Treat it like a password.

---

## 🗂️ Repository structure

The main project files are organised like this:

```text
LINKDOWN/
│
├── LINKDOWN.py
├── README.md
├── requirements.txt
├── .gitignore
│
└── docs/
    └── screenshots/
        ├── screenshots-1.png
        ├── screenshots-2.png
        ├── screenshots-3.png
        ├── screenshots-4.png
        └── screenshots-5.png
```

Build outputs such as `build/`, `dist/` and PyInstaller spec files are excluded from normal Git tracking by `.gitignore`. The compiled Windows application is distributed through GitHub Releases.

---

## ❓ Troubleshooting

<details>
<summary><strong>LINKDOWN says yt-dlp is missing</strong></summary>

Install or update yt-dlp in the same Python environment used to run LINKDOWN:

```powershell
python -m pip install --upgrade yt-dlp
```

If using the packaged EXE, check that you are running the latest release and that the application files have not been quarantined or removed by security software.

</details>

<details>
<summary><strong>Instagram content is not downloading</strong></summary>

Some Instagram posts require an authorised login session. Public content may work without cookies, but availability varies. Never share your login cookies or session data.

</details>

<details>
<summary><strong>Pinterest link is not working</strong></summary>

Short links, removed pins, restricted content and website changes can prevent extraction. Try a valid public pin URL and update yt-dlp when running from source.

</details>

<details>
<summary><strong>Audio and video are not merged</strong></summary>

Install FFmpeg and ensure that `ffmpeg.exe` is available on `PATH` or in a location LINKDOWN checks. Restart the application after changing the setup.

</details>

<details>
<summary><strong>A selected quality is unavailable</strong></summary>

The source decides which formats are available. Try automatic quality or a lower maximum resolution.

</details>

<details>
<summary><strong>The EXE does not open on another PC</strong></summary>

Test the EXE on a clean Windows PC, check Windows security/quarantine notifications, and confirm that any optional external dependency required by your selected workflow is available. Unsigned applications may show a Windows security warning.

</details>

<details>
<summary><strong>Download appears complete but I cannot find the file</strong></summary>

Check the selected output folder and the activity log. Confirm that the download finished successfully and that the file was not moved by another application.

</details>

---

## 🔐 Privacy, copyright and responsible use

LINKDOWN is a download utility, not a permission system.

- Download only content you own, have permission to download, or are legally entitled to save.
- Respect copyright, privacy, website terms and access restrictions.
- Do not use the application to access private content without permission.
- Do not publish personal download history or private media.
- Keep cookies, tokens, passwords and other credentials out of source control.
- Website support is subject to change and is not guaranteed.

---

## 📄 License

No open-source license has been selected for this repository yet. Until a license is added, do not assume that others have permission to copy, modify, redistribute or commercially use this project.

Any future license choice should also account for third-party libraries, fonts, icons and other bundled assets.

---

## 🧭 Releases and updates

- **Latest Windows release:** [LINKDOWN Releases](https://github.com/erenyeager94/LINKDOWN/releases/latest)
- **All versions:** [Release history](https://github.com/erenyeager94/LINKDOWN/releases)
- **Source code:** [GitHub repository](https://github.com/erenyeager94/LINKDOWN)

---

<div align="center">

## 🔻 LINKDOWN

**A cleaner workspace for supported media downloads.**

Built with Python · PyQt6 · yt-dlp

[⬇️ Download LINKDOWN](https://github.com/erenyeager94/LINKDOWN/releases/latest) · [⭐ View Repository](https://github.com/erenyeager94/LINKDOWN)

<sub>Created by <a href="https://github.com/erenyeager94">erenyeager94</a></sub>

</div>
