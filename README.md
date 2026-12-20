::: {align="center"}
# 🔻 LINKDOWN

### MEDIA DOWNLOADER • WINDOWS DESKTOP

**A focused desktop experience for managing supported media downloads.**

`<br>`{=html}

![Platform](https://img.shields.io/badge/Platform-Windows%2010%2B-111827?style=for-the-badge&logo=windows&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.x-3776AB?style=for-the-badge&logo=python&logoColor=white)
![UI](https://img.shields.io/badge/UI-PyQt6-41CD52?style=for-the-badge)
![Status](https://img.shields.io/badge/Project-LINKDOWN-B5121B?style=for-the-badge)

`<br>`{=html}

[Features](#-features) · [Installation](#-installation) ·
[Usage](#-usage) · [Build](#-build-for-windows) ·
[Troubleshooting](#-troubleshooting)
:::

------------------------------------------------------------------------

## ⬇️ Download for Windows

**Want to use LINKDOWN without installing Python?** Download the ready-to-run Windows application:

[**Download LINKDOWN v1.0.0 (Windows EXE)**](https://github.com/erenyeager94/LINKDOWN/releases/latest)

[View all releases](https://github.com/erenyeager94/LINKDOWN/releases)

The green **Code → Download ZIP** option downloads the project source code, not the ready-to-run application. For the app, use the Release link above.

## ✦ About

**LINKDOWN** is a Windows desktop application built with **Python** and
**PyQt6**. Its custom black-and-neon-red HUD interface brings download
controls, progress information, activity logs, a speed graph, and
output-folder access into one workspace.

It uses `yt-dlp` for supported platforms and built-in handling for
supported direct media links.

> \[!IMPORTANT\] Use LINKDOWN only for content you own, have permission
> to download, or are otherwise legally entitled to save. Respect
> copyright, privacy, platform terms, and access restrictions. The
> application does not grant permission to download content.

## ⚡ Features

  -----------------------------------------------------------------------
  Area                                What it offers
  ----------------------------------- -----------------------------------
  **Sources**                         Supported YouTube videos, Shorts,
                                      playlists and Mix/Radio lists;
                                      supported Instagram and Pinterest
                                      media; direct image, video and file
                                      URLs

  **Download modes**                  Video or audio-only

  **Quality**                         Automatic selection and maximum
                                      height options up to 2160p

  **Progress**                        Progress, speed and estimated time
                                      remaining when provided by the
                                      source

  **Controls**                        Pause/stop controls; direct-file
                                      resume when the server supports it

  **Workspace**                       Output-folder selection, file
                                      browsing, activity logs and a live
                                      speed graph

  **Interface**                       Dark HUD-inspired layout with
                                      neon-red accents

  **Media processing**                Optional FFmpeg support for merging
                                      separate audio and video streams
  -----------------------------------------------------------------------

*Source availability varies by website, URL, region, login requirements
and the installed `yt-dlp` version. Some platform features may stop
working when a website changes.*

## 🖥️ Screenshots

<div align="center">
  <img src="docs/screenshots/screenshots-1.png" alt="LINKDOWN main application window" width="850">
  <p><em>LINKDOWN main interface</em></p>
</div>

| Screenshot 2 | Screenshot 3 |
|:---:|:---:|
| ![LINKDOWN screenshot 2](docs/screenshots/screenshots-2.png) | ![LINKDOWN screenshot 3](docs/screenshots/screenshots-3.png) |

| Screenshot 4 | Screenshot 5 |
|:---:|:---:|
| ![LINKDOWN screenshot 4](docs/screenshots/screenshots-4.png) | ![LINKDOWN screenshot 5](docs/screenshots/screenshots-5.png) |

## 🧰 Requirements

-   Windows 10 or later
-   A Python version supported by the installed PyQt6 release
-   PyQt6
-   yt-dlp
-   FFmpeg (optional; useful for merging separate audio/video streams)

## 🚀 Installation

### 1. Get the project

``` powershell
git clone https://github.com/erenyeager94/LINKDOWN.git
cd LINKDOWN
```

### 2. Create and activate a virtual environment

``` powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

``` bat
.venv\Scripts\activate.bat
```

### 3. Install dependencies

If the repository contains a maintained `requirements.txt`:

``` powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Otherwise, install the core packages:

``` powershell
python -m pip install --upgrade pip
python -m pip install PyQt6 yt-dlp
```

## ▶️ Usage

Run the application from the project folder:

``` powershell
python LINKDOWN.py
```

Paste a supported URL into the application, choose the available
download options and output folder, then start the download.

## 🎬 FFmpeg (optional)

FFmpeg may be needed when a selected format requires separate audio and
video streams to be merged.

1.  Install FFmpeg using a trusted distribution.
2.  Make `ffmpeg.exe` available on your system `PATH`, or place it where
    the application expects it.
3.  Restart LINKDOWN and test a permitted download.

Without FFmpeg, some formats may not be merged into a single output
file.

## 📦 Build for Windows

You can package LINKDOWN with PyInstaller. First install it:

``` powershell
python -m pip install pyinstaller
```

A **single-file** Windows build (the recipient does not need a separate `_internal` folder) can be created with:

``` powershell
python -m PyInstaller --noconfirm --clean --onefile --windowed --name LINKDOWN --icon="LINKDOWN.ico" --collect-all yt_dlp LINKDOWN.py
```

The output is:

``` text
dist/
└── LINKDOWN.exe
```

PyInstaller extracts bundled files to a temporary location while the app runs. Test the EXE on another Windows PC before sharing it. Optional external tools such as FFmpeg may still need to be installed or bundled separately.

Test the packaged application on a separate or clean Windows environment
before sharing it. Confirm that fonts, icons, FFmpeg and any other
external resources required by your code are included or available.

## 🔧 Troubleshooting

```{=html}
<details>
```
```{=html}
<summary>
```
`<strong>`{=html}"yt-dlp missing in this runtime"`</strong>`{=html}
```{=html}
</summary>
```
Install or update yt-dlp in the same Python environment used to run
LINKDOWN:

``` powershell
python -m pip install --upgrade yt-dlp
```

```{=html}
</details>
```
```{=html}
<details>
```
```{=html}
<summary>
```
`<strong>`{=html}Audio and video are not merged`</strong>`{=html}
```{=html}
</summary>
```
Install FFmpeg and ensure `ffmpeg.exe` is available on `PATH` or in the
location expected by the application.

```{=html}
</details>
```
```{=html}
<details>
```
```{=html}
<summary>
```
`<strong>`{=html}A platform URL is not working`</strong>`{=html}
```{=html}
</summary>
```
Update yt-dlp and retry:

``` powershell
python -m pip install --upgrade yt-dlp
```

Some content may require account access or may be unavailable to the
extractor. Only use an account session you are authorised to use.

```{=html}
</details>
```
```{=html}
<details>
```
```{=html}
<summary>
```
`<strong>`{=html}Download appears complete but a file is
missing`</strong>`{=html}
```{=html}
</summary>
```
Check the application log and selected output folder. Playlist metadata
and progress information are not always available or exact.

```{=html}
</details>
```
## 🔒 Privacy & safe handling

-   Never commit `cookies.txt`, browser cookie databases, login tokens,
    passwords or `.env` files.
-   Do not publish personal download history or private output files.
-   Do not share browser session data.
-   If a secret is accidentally pushed to a public repository, revoke or
    rotate it; deleting it in a later commit does not remove it from Git
    history.

## 🧱 Technology

`Python` · `PyQt6` · `yt-dlp` · `FFmpeg` (optional) · `urllib` ·
`QThread` · `PyInstaller`

## 📄 License

No license has been selected for this repository yet. Until a license is
added, others should not assume they have permission to copy, modify or
redistribute the project.

Before choosing a license, make sure you also have permission to
redistribute any bundled fonts, icons and other assets.

------------------------------------------------------------------------

::: {align="center"}
**LINKDOWN**\
*Built for a cleaner download workflow.*

`<sub>`{=html}Created by
`<a href="https://github.com/erenyeager94">`{=html}erenyeager94`</a>`{=html}`</sub>`{=html}
:::
