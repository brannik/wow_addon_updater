#!/usr/bin/env python3
"""
Build script to create a standalone .exe for the WoW Addon Updater.
Run this script after installing PyInstaller: pip install pyinstaller

ICON: Place your icon.png or icon.ico file in this folder (same as main.py) before building.
      PNG will be automatically converted to ICO for the executable.
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path


def convert_png_to_ico(png_path, ico_path, sizes=None):
    """Convert PNG to ICO with multiple sizes for Windows."""
    if sizes is None:
        sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]

    try:
        from PIL import Image
        img = Image.open(png_path)
        # Convert to RGBA if not already
        if img.mode != 'RGBA':
            img = img.convert('RGBA')
        # Save as ICO with multiple sizes
        img.save(ico_path, format='ICO', sizes=sizes)
        print(f"Converted {png_path} -> {ico_path}")
        return True
    except ImportError:
        print("Pillow not installed. Install with: pip install pillow")
        return False
    except Exception as e:
        print(f"Failed to convert PNG to ICO: {e}")
        return False


def find_icon(script_dir):
    """Find icon file (prefers .ico, falls back to .png and converts)."""
    ico_path = script_dir / "icon.ico"
    png_path = script_dir / "icon.png"

    # If .ico exists, use it
    if ico_path.exists():
        return str(ico_path), False

    # If .png exists, convert to .ico
    if png_path.exists():
        print(f"Found {png_path}, converting to ICO...")
        if convert_png_to_ico(png_path, ico_path):
            return str(ico_path), True  # True = was converted (temp file)
        else:
            print("Conversion failed, building without icon")
            return None, False

    return None, False


def build_exe():
    """Build the standalone executable."""
    script_dir = Path(__file__).parent
    main_script = script_dir / "main.py"
    theme_script = script_dir / "wow_theme.py"
    output_dir = script_dir / "dist"
    build_dir = script_dir / "build"
    release_dir = script_dir / "release"

    # Clean previous builds
    if output_dir.exists():
        shutil.rmtree(output_dir)
    if build_dir.exists():
        shutil.rmtree(build_dir)

    # Find/convert icon
    icon_path, is_temp = find_icon(script_dir)
    icon_arg = f"--icon={icon_path}" if icon_path else "--icon=NONE"

    if icon_path:
        print(f"Using icon: {icon_path}")
    else:
        print("No icon found (icon.ico or icon.png). Building without custom icon.")
        print("Place icon.png or icon.ico in this folder for a custom icon.")

    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--name=WoWAddonUpdater",
        "--onefile",                    # Single executable file
        "--windowed",                   # No console window (GUI app)
        "--clean",                      # Clean cache before building
        "--noconfirm",                  # Overwrite output without asking
        "--add-data=requirements.txt;.",  # Include requirements
        "--add-data=wow_theme.py;.",     # Include theme module
        icon_arg,                        # Application icon
        str(main_script)
    ]

    print("=" * 60)
    print("Building WoW Addon Updater executable...")
    print(f"Main script: {main_script}")
    print(f"Theme module: {theme_script}")
    print("=" * 60)
    print(f"Command: {' '.join(cmd)}")
    print()

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("Build successful!")
        print(f"Executable created at: {output_dir / 'WoWAddonUpdater.exe'}")

        # Copy to a release folder for easy distribution
        release_dir.mkdir(exist_ok=True)

        exe_path = output_dir / "WoWAddonUpdater.exe"
        if exe_path.exists():
            shutil.copy2(exe_path, release_dir / "WoWAddonUpdater.exe")
            print(f"Copied to release folder: {release_dir / 'WoWAddonUpdater.exe'}")

        # Also copy config file template if it exists
        config_template = script_dir / "updater_config.json"
        if config_template.exists():
            shutil.copy2(config_template, release_dir / "updater_config.json")

        # Clean up temp icon if we converted one
        if is_temp and icon_path:
            try:
                os.remove(icon_path)
                print("Cleaned up temporary icon.ico")
            except Exception:
                pass

        print()
        print("=" * 60)
        print("DONE! Your portable exe is ready at:")
        print(f"  {release_dir / 'WoWAddonUpdater.exe'}")
        print("=" * 60)

    except subprocess.CalledProcessError as e:
        print(f"Build failed with exit code {e.returncode}")
        print(f"STDOUT:\n{e.stdout}")
        print(f"STDERR:\n{e.stderr}")
        # Clean up temp icon on failure too
        if is_temp and icon_path:
            try:
                os.remove(icon_path)
            except Exception:
                pass
        sys.exit(1)
    except FileNotFoundError:
        print("PyInstaller not found. Install it first: pip install pyinstaller")
        sys.exit(1)


if __name__ == "__main__":
    build_exe()