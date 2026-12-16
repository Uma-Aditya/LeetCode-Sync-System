# LeetCode Sync System

An automated pipeline combining a Chrome Manifest V3 extension and a local Python Flask server to capture accepted LeetCode submissions, format them with metadata headers, update a Markdown progress table, and commit and push solutions to a local Git repository.

## Overview

Manually copying accepted LeetCode solutions into a GitHub DSA repository is repetitive. This project uses a browser content script (`leet-extension/content.js`) to watch LeetCode problem pages for an `"Accepted"` result and send the code and submission metadata to a local Flask server (`leet-sync-server/server.py`), which writes the file and syncs it via Git.

## Features

### Implemented
- **Chrome Extension (Manifest V3):** Injects `content.js` on `https://leetcode.com/problems/*`, observes DOM mutations for `"Accepted"` submissions, and extracts problem title, difficulty, language, runtime, memory, and editor code.
- **Local Flask Sync API (`POST /sync`):** Receives submission JSON payloads, maps 22 language names to file extensions, writes solution files with a metadata comment header, regenerates `README.md` with a summary table and LeetCode stats card, and runs `git add`, `git commit`, `git pull --rebase`, and `git push`.

### Partially Implemented / Unconfigured
- **Target Repository Directory (`daily-dsa/`):** Exists in this repository as an empty directory; `server.py` currently points to a hardcoded local path (`H:\LeetCode-Sync-System\daily-dsa`).
- **Complexity Metadata:** `server.py` inserts static placeholder comments (`Time Complexity: O(N)  // Replace with actual`, `Space Complexity: O(1) // Replace with actual`).

## Technology Stack

- **Browser Extension:** JavaScript (Chrome Extension Manifest V3)
- **Local Server:** Python, Flask, Flask-CORS, GitPython (`git`)

## Project Folder Structure

```text
LeetCode-Sync-System/
├── daily-dsa/                    # Empty placeholder directory for synced solutions
├── leet-extension/
│   ├── content.js                # LeetCode DOM observer and submission scraper
│   └── manifest.json             # Chrome Manifest V3 configuration
└── leet-sync-server/
    ├── requirements.txt          # Currently empty (0 bytes)
    └── server.py                 # Flask /sync endpoint and GitPython automation
```

## Prerequisites

- Python 3
- Google Chrome (or Chromium-based browser)
- Git configured with push access to your target DSA repository

## Installation and Setup

1. Clone the repository:
   ```bash
   git clone https://github.com/Uma-Aditya/LeetCode-Sync-System.git
   cd LeetCode-Sync-System
   ```

2. Install the Python packages required by `leet-sync-server/server.py` (note that `leet-sync-server/requirements.txt` is currently empty):
   ```bash
   pip install flask flask-cors gitpython
   ```

3. Update the configuration constants at the top of `leet-sync-server/server.py` to match your local environment before running:
   - `REPO_PATH`: Local path to your initialized Git repository for synced solutions.
   - `PROFILE_URL`: Your LeetCode profile URL.

4. Load the Chrome extension:
   - Open `chrome://extensions/` in Chrome.
   - Enable **Developer mode**.
   - Click **Load unpacked** and select the `leet-extension/` directory.

## How to Run

Start the local sync server (listens on `http://localhost:5000`):

```bash
python leet-sync-server/server.py
```

Submit a solution on `https://leetcode.com/problems/*`; when `"Accepted"` appears, the extension sends the payload to `http://localhost:5000/sync`.

## Known Limitations

- **Hardcoded Local Path & Profile:** `leet-sync-server/server.py` hardcodes `REPO_PATH = r"H:\LeetCode-Sync-System\daily-dsa"` and `PROFILE_URL = "https://leetcode.com/u/Uma-Aditya/"`.
- **Empty `requirements.txt`:** `leet-sync-server/requirements.txt` is 0 bytes and does not list `flask`, `flask-cors`, or `gitpython`.
- **Single-Submission Flag:** In `leet-extension/content.js`, `submitted` is set to `true` after the first accepted submission and is never reset, so navigating between problems in LeetCode's SPA without a full page reload prevents subsequent syncs.
- **Fragile DOM Scraping:** `content.js` reads `.view-line` elements from Monaco Editor (which virtualizes long files), splits `document.title` on `"-"` (truncating hyphenated problem names), and falls back to `"python3"` if the language selector is not matched.

## License

No license file is currently present in this repository.
