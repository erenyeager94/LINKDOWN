
LINKDOWN
<p align="center"> <strong>LINKDOWN — Neon Red Media Downloader</strong><br> A Python + PyQt6 desktop media downloader with a futuristic black-and-neon-red HUD interface. </p><p align="center"> <img src="docs/screenshots/screenshot-1.png" alt="LINKDOWN main interface" width="800"> </p><p align="center"> <em>Replace the screenshot above with your first application screenshot.</em> </p>
Overview
LINKDOWN is a Windows desktop application built with Python and PyQt6. It provides a graphical interface for managing supported media downloads from YouTube, Instagram, Pinterest, and direct media URLs through yt-dlp and built-in direct-file download handling.

The application combines download controls, progress information, a live speed graph, output-folder browsing, and a custom black-and-neon-red HUD design.

Responsible use: Download only content you own, have permission to download, or are otherwise legally entitled to save. Respect copyright, website terms, privacy, and access restrictions. LINKDOWN does not grant permission to download any content.

Features
Supported sources and media types
YouTube videos and Shorts
YouTube playlists
YouTube Mix/Radio lists (limited to the first 25 items)
Instagram Reels and posts, where supported by the extractor and account access
Pinterest media, with a fallback resolver for supported public media pages
Direct image URLs
Direct video/file URLs
Availability depends on the source website, the URL, region, login requirements, and the installed yt-dlp version.

Download options
Video or audio-only mode
Automatic quality selection
Maximum video-height selection: 720p, 1080p, 1440p, or 2160p
Output-folder selection
Download progress, speed, and ETA display
Pause/stop control
Resume support for direct-file downloads when the server supports HTTP range requests
Optional FFmpeg integration for merging separate video and audio streams
Interface
Black background with neon-red HUD styling
Programming Console for URL and download controls
Scene and Active information panels
Server and Files tabs
Network Feed
Coding Console and log output
Decoding Console with progress bar and speed graph
Live clock and output-folder file browser
Screenshots
Add your five application screenshots to docs/screenshots/ using these exact filenames, or update the paths below to match your filenames.

Screenshot	Description
screenshot-1.png	Main LINKDOWN dashboard
screenshot-2.png	URL input and download controls
screenshot-3.png	Download progress and speed graph
screenshot-4.png	Coding Console and Network Feed
screenshot-5.png	Server panel and downloaded files
Screenshot gallery
<p align="center"> <img src="docs/screenshots/screenshot-1.png" alt="Main dashboard" width="48%"> <img src="docs/screenshots/screenshot-2.png" alt="Download controls" width="48%"> <img src="docs/screenshots/screenshot-3.png" alt="Download progress" width="48%"> <img src="docs/screenshots/screenshot-4.png" alt="Console panels" width="48%"> <img src="docs/screenshots/screenshot-5.png" alt="Files panel" width="48%"> </p>
Requirements
Windows 10 or later (the project is designed primarily for Windows)
Python 3.10 or later recommended
PyQt6
yt-dlp
FFmpeg (optional; recommended for merging video and audio formats)
The exact Python version supported by your installed PyQt6 and yt-dlp releases may vary. Use a currently supported Python release for your environment.

Run from source
Open Command Prompt or PowerShell in the project folder.

1. Create a virtual environment
py -m venv .venv
2. Activate it
.\.venv\Scripts\Activate.ps1
If PowerShell blocks activation, use Command Prompt:

.venv\Scripts\activate.bat
3. Install dependencies
python -m pip install --upgrade pip
python -m pip install PyQt6 yt-dlp
4. Start LINKDOWN
Replace main.py with the actual filename of your Python application:

python main.py
FFmpeg setup (optional)
FFmpeg is used when LINKDOWN needs to merge separate video and audio streams.

Install FFmpeg from its official distribution source.
Make sure ffmpeg.exe is available on your system PATH, or place ffmpeg.exe beside the application script/executable.
Restart LINKDOWN after changing the setup.
Without FFmpeg, some formats may download without being merged into a single MP4 file.

yt-dlp setup
LINKDOWN supports the Python yt_dlp package and can also use a yt-dlp.exe executable if available.

Install the Python package in the same environment used to run the app:

python -m pip install --upgrade yt-dlp
Keep yt-dlp updated because source websites frequently change their extraction behaviour.

Build a Windows executable
The recommended first build is a one-folder package. It is generally easier to troubleshoot than a single-file executable.

1. Install PyInstaller
python -m pip install pyinstaller
2. Build
Replace main.py with your actual Python filename:

pyinstaller --noconfirm --clean --windowed --onedir --name LINKDOWN --collect-all yt_dlp main.py
The packaged application will be created in:

dist/
└── LINKDOWN/
    ├── LINKDOWN.exe
    └── supporting files...
3. Test the packaged application
Run dist\LINKDOWN\LINKDOWN.exe.
Test the interface and output-folder selection.
Test a URL you are authorised to download.
Confirm that the required runtime dependencies are available.
If FFmpeg is needed, place ffmpeg.exe beside LINKDOWN.exe or ensure it is on PATH.
Do not assume that an executable built on one computer will contain every external program. Test the packaged folder on a clean Windows environment before publishing it.

Suggested project structure
LINKDOWN/
│
├── main.py
├── README.md
├── requirements.txt
├── .gitignore
│
├── assets/
│   └── Slytheris Bloodie.ttf
│
├── docs/
│   └── screenshots/
│       ├── screenshot-1.png
│       ├── screenshot-2.png
│       ├── screenshot-3.png
│       ├── screenshot-4.png
│       └── screenshot-5.png
│
└── dist/
    └── LINKDOWN/
        └── LINKDOWN.exe
This is a suggested layout. Update the paths and filenames to match the files actually included in your repository.

Configuration notes
The current source code defines these defaults:

Scanlines: enabled
Automatic start on paste: disabled
Automatic Instagram cookie handling: enabled for detected Instagram posts/Reels
YouTube Mix limit: 25 items
Generic-source limit: 1 item
Concurrent fragment downloads: 16
These values are configured near the top of the Python source file.

Privacy and credentials
Never commit cookies.txt to a public repository.
Do not publish browser cookie databases, login tokens, passwords, or personal download data.
Keep personal configuration and local output folders out of Git.
If a credential file was accidentally committed, removing it in a later commit is not enough; revoke or rotate the affected credentials and clean the repository history.
Known limitations
Website extraction can stop working when a platform changes its website or access rules.
Some sources require a valid login session or may block automated requests.
Browser-cookie access can fail if the browser is open, its profile is locked, or the operating system denies access.
Playlist item counts and progress information may not always be available before downloading.
The speed graph and progress display depend on progress data provided by the downloader.
Direct-file resume depends on server support for HTTP range requests.
FFmpeg is external to the Python package and may need to be installed or packaged separately.
A successful process exit does not necessarily mean every item in a playlist was downloaded; check the application log and output folder.
Troubleshooting
yt-dlp missing in this runtime
Install yt-dlp in the same Python environment used to launch LINKDOWN:

python -m pip install --upgrade yt-dlp
Alternatively, place a compatible yt-dlp.exe beside the script or packaged executable.

Video and audio are not merged
Install FFmpeg and make sure ffmpeg.exe is on PATH or beside the application executable.

Instagram download fails
Some Instagram content requires account access and may not be available to the extractor. Use only your own authorised session. Do not share or upload your cookies file.

A source URL no longer works
Update yt-dlp:

python -m pip install --upgrade yt-dlp
Then retry with a URL you are authorised to access and download.

Technology stack
Python
PyQt6
yt-dlp
FFmpeg (optional)
urllib
threading through QThread
PyInstaller (for Windows executable packaging)
License
No license has been selected yet. Until a license is added, do not assume that others have permission to copy, modify, redistribute, or commercially use this project.

If you intend to publish LINKDOWN as open source, choose a license and add its full text in a LICENSE file. Also confirm that you have permission to redistribute any bundled fonts, icons, and other assets.

Author
LINKDOWN Project

Add your GitHub username, project contact details, and repository URL here before publishing.