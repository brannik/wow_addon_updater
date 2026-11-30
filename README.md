# WoW 3.3.5a Addon Updater

A portable Windows application to check and update WoW addons from a GitHub Pages repository.

## Features

- **Portable** - Single .exe file, no installation required
- **Folder Selection** - Point to your WoW `Interface/AddOns` folder (path saved for future runs)
- **Version Comparison** - Reads local addon versions from `.toc` files and compares with remote
- **Visual Status** - Color-coded list: updates available, up to date, not installed, newer local version
- **One-Click Updates** - Update individual addons or all at once
- **Automatic Backups** - Creates timestamped backups before updating
- **GitHub Pages Support** - Fetches addons from `https://brannik.github.io/addons/`

## Quick Start

### Option 1: Run from Source (Python)
```bash
# Requires Python 3.8+
python main.py
```

### Option 2: Use Pre-built Executable
Download `WoWAddonUpdater.exe` from the `release/` folder and run it directly.

## Building the Executable

```bash
# Install PyInstaller
pip install pyinstaller

# Build
python build_exe.py
```

The executable will be in `release/WoWAddonUpdater.exe`

## Usage

1. **First Run**: Click "Browse..." and select your WoW `Interface/AddOns` folder (e.g., `C:\Program Files (x86)\World of Warcraft\Interface\AddOns`)
2. **Save Path**: Click "Save Path" to remember the folder for next time
3. **Check Updates**: Click "Check for Updates" to scan local addons and compare with the GitHub Pages repository
4. **Update**: 
   - Double-click an addon with "Update Available" to update it
   - Or click "Update All" to update all outdated addons at once
5. **Backups**: Backups are stored in `addon_backups/` folder next to the executable

## Repository Structure

The updater expects your GitHub Pages repo to have this structure:
```
https://brannik.github.io/addons/
├── AddonName1/
│   ├── AddonName1.toc
│   └── ... (other addon files)
├── AddonName2/
│   ├── AddonName2.toc
│   └── ... (other addon files)
└── ...
```

Each addon should be in its own folder with a `.toc` file containing version info:
```
## Interface: 30300
## Title: MyAddon
## Version: 1.2.3
## Notes: Description
```

## How It Works

1. Scans local `AddOns` folder for subdirectories with `.toc` files
2. Parses `.toc` files to get addon name and version
3. Fetches addon list from GitHub API (`https://api.github.com/repos/brannik/brannik.github.io/contents/addons`)
4. For each addon, fetches the remote `.toc` file to get the latest version
5. Compares versions and displays status
6. On update: downloads the entire repo as ZIP, extracts only the needed addon folder

## Backup System

- Backups are created automatically before each update
- Stored in `addon_backups/` folder with timestamp: `AddonName_YYYYMMDD_HHMMSS/`
- Use "Open Backup Folder" button to access backups
- To restore: copy backup folder contents back to WoW AddOns folder

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "Cannot check" status | GitHub API rate limited or network issue. Try again later. |
| "Not in Repository" | Addon folder name doesn't match remote folder name exactly. |
| Update fails | Check internet connection; GitHub may be blocking automated requests. |
| Path not saved | Run as Administrator or ensure write permissions in exe folder. |

## Requirements

- Windows 10/11
- Python 3.8+ (for running from source)
- Internet connection (for checking/downloading updates)

## License

Free to use and modify for personal WoW addon management.