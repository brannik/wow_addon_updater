#!/usr/bin/env python3
"""
WoW 3.3.5a Addon Updater - WotLK Themed
A portable Windows application to check and update WoW addons from a GitHub Pages repository.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import json
import shutil
import zipfile
import threading
import re
from datetime import datetime
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
import configparser
import tempfile
import sys

# Import WotLK theme
from wow_theme import (
    apply_wotlk_theme,
    find_and_set_icon,
    WOTLK_COLORS,
    WOTLK_FONTS,
    get_resource_path
)


# ============================================================================
# CONFIGURATION
# ============================================================================

GITHUB_OWNER = "brannik"
GITHUB_REPO = "brannik.github.io"
GITHUB_API_BASE = f"https://api.github.com/repos/{GITHUB_OWNER}/{GITHUB_REPO}"
GITHUB_RAW_BASE = f"https://raw.githubusercontent.com/{GITHUB_OWNER}/{GITHUB_REPO}/main"
GITHUB_ZIP_URL = f"https://github.com/{GITHUB_OWNER}/{GITHUB_REPO}/archive/refs/heads/main.zip"
ADDONS_API_URL = f"{GITHUB_API_BASE}/contents/addons"

CONFIG_FILE = "updater_config.json"
BACKUP_FOLDER = "addon_backups"


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def load_config():
    """Load saved configuration."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except Exception:
            pass
    return {"wow_addons_path": "", "last_update_check": None, "show_other_addons": True}


def save_config(config):
    """Save configuration to file."""
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        print(f"Failed to save config: {e}")


def parse_toc_file(toc_path):
    """Parse a WoW .toc file to extract addon metadata."""
    metadata = {
        "name": "",
        "version": "",
        "title": "",
        "notes": "",
        "author": ""
    }

    try:
        with open(toc_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        for line in content.split('\n'):
            line = line.strip()
            if line.startswith('## Title:'):
                metadata["title"] = line[9:].strip()
                if not metadata["name"]:
                    metadata["name"] = metadata["title"]
            elif line.startswith('## Version:'):
                metadata["version"] = line[11:].strip()
            elif line.startswith('## Notes:'):
                metadata["notes"] = line[9:].strip()
            elif line.startswith('## Author:'):
                metadata["author"] = line[10:].strip()

    except Exception as e:
        print(f"Error parsing {toc_path}: {e}")

    return metadata


def scan_local_addons(addons_path):
    """Scan the WoW addons folder for installed addons and their versions."""
    addons = []

    if not os.path.exists(addons_path):
        return addons

    for item in os.listdir(addons_path):
        item_path = os.path.join(addons_path, item)
        if os.path.isdir(item_path):
            toc_files = [f for f in os.listdir(item_path) if f.lower().endswith('.toc')]
            if toc_files:
                toc_path = os.path.join(item_path, toc_files[0])
                metadata = parse_toc_file(toc_path)
                metadata["folder_name"] = item
                metadata["local_path"] = item_path
                metadata["toc_file"] = toc_files[0]
                addons.append(metadata)

    return addons


def fetch_remote_addons():
    """Fetch list of available addons from GitHub API."""
    addons = []

    try:
        req = Request(ADDONS_API_URL, headers={'User-Agent': 'WoW-Addon-Updater'})
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        for item in data:
            if item['type'] == 'dir':
                addons.append({
                    "name": item['name'],
                    "folder_name": item['name'],
                    "api_url": item['url'],
                    "download_url": item.get('download_url', ''),
                    "html_url": item.get('html_url', '')
                })

    except Exception as e:
        print(f"GitHub API failed: {e}")

    return addons


def fetch_remote_toc_content(addon_folder_name):
    """Fetch the .toc file content from GitHub raw URL."""
    try:
        toc_names = [
            f"{addon_folder_name}.toc",
            f"{addon_folder_name.lower()}.toc",
            f"{addon_folder_name.upper()}.toc"
        ]

        for toc_name in toc_names:
            toc_url = f"{GITHUB_RAW_BASE}/addons/{addon_folder_name}/{toc_name}"
            req = Request(toc_url, headers={'User-Agent': 'WoW-Addon-Updater'})
            try:
                with urlopen(req, timeout=10) as response:
                    return response.read().decode('utf-8', errors='ignore')
            except HTTPError as e:
                if e.code == 404:
                    continue
                raise
    except Exception as e:
        print(f"Failed to fetch remote TOC for {addon_folder_name}: {e}")
    return None


def parse_version_from_toc(toc_content):
    """Extract version from TOC content."""
    if not toc_content:
        return None
    for line in toc_content.split('\n'):
        line = line.strip()
        if line.startswith('## Version:'):
            return line[11:].strip()
    return None


def fetch_addon_file_list(addon_folder_name):
    """Fetch list of files in an addon folder from GitHub API (recursive)."""
    try:
        url = f"{ADDONS_API_URL}/{addon_folder_name}"
        req = Request(url, headers={'User-Agent': 'WoW-Addon-Updater'})
        with urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode())

        files = []
        for item in data:
            if item['type'] == 'file':
                files.append({
                    'name': item['name'],
                    'path': item['path'],
                    'download_url': item['download_url'],
                    'size': item.get('size', 0)
                })
            elif item['type'] == 'dir':
                sub_files = fetch_addon_file_list(f"{addon_folder_name}/{item['name']}")
                files.extend(sub_files)
        return files
    except Exception as e:
        print(f"Failed to fetch file list for {addon_folder_name}: {e}")
        return []


def download_addon_files(addon_folder_name, destination_path):
    """Download only the files for a specific addon using GitHub API."""
    try:
        files = fetch_addon_file_list(addon_folder_name)
        if not files:
            print(f"No files found for {addon_folder_name}")
            return False

        dest_folder = os.path.join(destination_path, addon_folder_name)
        os.makedirs(dest_folder, exist_ok=True)

        for file_info in files:
            try:
                req = Request(file_info['download_url'], headers={'User-Agent': 'WoW-Addon-Updater'})
                with urlopen(req, timeout=15) as response:
                    content = response.read()

                rel_path = file_info['path'].replace(f"addons/{addon_folder_name}/", "", 1)
                dest_file = os.path.join(dest_folder, rel_path)
                os.makedirs(os.path.dirname(dest_file), exist_ok=True)

                with open(dest_file, 'wb') as f:
                    f.write(content)

            except Exception as e:
                print(f"Failed to download {file_info['name']}: {e}")

        return True

    except Exception as e:
        print(f"Failed to download addon {addon_folder_name}: {e}")
        return False


def backup_addon(addon_folder_name, addons_path):
    """Create a backup of an addon before updating."""
    backup_dir = os.path.join(os.path.dirname(__file__), BACKUP_FOLDER)
    os.makedirs(backup_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_name = f"{addon_folder_name}_{timestamp}"
    backup_path = os.path.join(backup_dir, backup_name)

    source_path = os.path.join(addons_path, addon_folder_name)

    try:
        shutil.copytree(source_path, backup_path)
        return backup_path
    except Exception as e:
        print(f"Backup failed: {e}")
        return None


def compare_versions(local_ver, remote_ver):
    """Compare two version strings. Returns: -1 if local < remote, 0 if equal, 1 if local > remote."""
    def parse_ver(v):
        if not v or v in ("Unknown", "Not Installed", "Available", "N/A"):
            return [0]
        parts = re.split(r'[^0-9]+', str(v))
        return [int(p) for p in parts if p]

    local_parts = parse_ver(local_ver)
    remote_parts = parse_ver(remote_ver)

    max_len = max(len(local_parts), len(remote_parts))
    local_parts += [0] * (max_len - len(local_parts))
    remote_parts += [0] * (max_len - len(remote_parts))

    for l, r in zip(local_parts, remote_parts):
        if l < r:
            return -1
        elif l > r:
            return 1
    return 0


# ============================================================================
# MAIN APPLICATION CLASS
# ============================================================================

class WoWAddonUpdater:
    def __init__(self, root):
        self.root = root
        self.root.title("WoW 3.3.5a Addon Updater")
        self.root.geometry("1000x680")
        self.root.minsize(850, 500)

        # Set window icon
        find_and_set_icon(root)

        # Apply WotLK theme
        apply_wotlk_theme(root)

        # Load config
        self.config = load_config()

        # State
        self.local_addons = []
        self.remote_addons = []
        self.addon_status = []  # All addons combined
        self.filtered_status = []  # Currently displayed addons
        self.is_checking = False
        self.is_updating = False

        # UI state for show/hide other addons
        self.show_other_var = tk.BooleanVar(value=self.config.get("show_other_addons", True))

        # Setup UI
        self.setup_ui()
        self.load_saved_path()

    def setup_ui(self):
        # Configure root background
        self.root.configure(bg=WOTLK_COLORS["bg_dark"])

        # Main container with dark background
        main_frame = tk.Frame(self.root, bg=WOTLK_COLORS["bg_dark"], padx=15, pady=15)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # ===== HEADER BAR =====
        header_frame = tk.Frame(main_frame, bg=WOTLK_COLORS["bg_dark"])
        header_frame.pack(fill=tk.X, pady=(0, 15))

        # Title with gold accent
        title_label = tk.Label(header_frame,
                                text="WoW 3.3.5a Addon Updater",
                                font=WOTLK_FONTS["header_large"],
                                fg=WOTLK_COLORS["text_gold"],
                                bg=WOTLK_COLORS["bg_dark"])
        title_label.pack(side=tk.LEFT)

        # Version badge
        version_badge = tk.Label(header_frame,
                                  text="WotLK 3.3.5a",
                                  font=WOTLK_FONTS["mono_small"],
                                  fg=WOTLK_COLORS["text_gray"],
                                  bg=WOTLK_COLORS["bg_dark"])
        version_badge.pack(side=tk.LEFT, padx=(15, 0), anchor=tk.S)

        # Gold separator line
        sep = tk.Frame(main_frame, bg=WOTLK_COLORS["border_gold"], height=2)
        sep.pack(fill=tk.X, pady=(0, 15))

        # ===== FOLDER SELECTION SECTION =====
        folder_frame = tk.Frame(main_frame, bg=WOTLK_COLORS["bg_medium"],
                                 highlightbackground=WOTLK_COLORS["border_gold"],
                                 highlightthickness=1)
        folder_frame.pack(fill=tk.X, pady=(0, 15))
        folder_inner = tk.Frame(folder_frame, bg=WOTLK_COLORS["bg_medium"], padx=15, pady=12)
        folder_inner.pack(fill=tk.X)

        # Label
        folder_label = tk.Label(folder_inner,
                                 text="WoW Addons Folder",
                                 font=WOTLK_FONTS["header_medium"],
                                 fg=WOTLK_COLORS["text_gold"],
                                 bg=WOTLK_COLORS["bg_medium"])
        folder_label.pack(anchor=tk.W, pady=(0, 8))

        # Path entry with browse button
        path_frame = tk.Frame(folder_inner, bg=WOTLK_COLORS["bg_medium"])
        path_frame.pack(fill=tk.X)

        self.folder_var = tk.StringVar(value=self.config.get("wow_addons_path", ""))
        folder_entry = tk.Entry(path_frame,
                                 textvariable=self.folder_var,
                                 font=WOTLK_FONTS["body"],
                                 bg=WOTLK_COLORS["bg_light"],
                                 fg=WOTLK_COLORS["text_white"],
                                 insertbackground=WOTLK_COLORS["text_gold"],
                                 relief="flat",
                                 bd=5,
                                 highlightthickness=1,
                                 highlightbackground=WOTLK_COLORS["border_gold"],
                                 highlightcolor=WOTLK_COLORS["text_gold"])
        folder_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8), ipady=6)

        browse_btn = tk.Button(path_frame,
                                text="Browse...",
                                font=WOTLK_FONTS["button"],
                                bg=WOTLK_COLORS["btn_dark_bg"],
                                fg=WOTLK_COLORS["text_parchment"],
                                activebackground=WOTLK_COLORS["btn_dark_hover"],
                                activeforeground=WOTLK_COLORS["text_gold"],
                                relief="flat",
                                bd=0,
                                padx=16,
                                pady=6,
                                cursor="hand2",
                                command=self.browse_folder)
        browse_btn.pack(side=tk.LEFT, padx=2)

        save_btn = tk.Button(path_frame,
                              text="Save Path",
                              font=WOTLK_FONTS["button"],
                              bg=WOTLK_COLORS["btn_gold_bg"],
                              fg=WOTLK_COLORS["bg_dark"],
                              activebackground=WOTLK_COLORS["btn_gold_hover"],
                              activeforeground=WOTLK_COLORS["bg_dark"],
                              relief="flat",
                              bd=0,
                              padx=16,
                              pady=6,
                              cursor="hand2",
                              command=self.save_folder_path)
        save_btn.pack(side=tk.LEFT, padx=2)

        # ===== ACTION BAR =====
        action_frame = tk.Frame(main_frame, bg=WOTLK_COLORS["bg_dark"])
        action_frame.pack(fill=tk.X, pady=(0, 10))

        # Left side - main actions
        left_actions = tk.Frame(action_frame, bg=WOTLK_COLORS["bg_dark"])
        left_actions.pack(side=tk.LEFT)

        self.check_btn = tk.Button(left_actions,
                                    text="Check for Updates",
                                    font=WOTLK_FONTS["button"],
                                    bg=WOTLK_COLORS["btn_gold_bg"],
                                    fg=WOTLK_COLORS["bg_dark"],
                                    activebackground=WOTLK_COLORS["btn_gold_hover"],
                                    activeforeground=WOTLK_COLORS["bg_dark"],
                                    relief="flat",
                                    bd=0,
                                    padx=20,
                                    pady=8,
                                    cursor="hand2",
                                    command=self.start_check_updates)
        self.check_btn.pack(side=tk.LEFT, padx=4)

        self.update_all_btn = tk.Button(left_actions,
                                         text="Update All Visible",
                                         font=WOTLK_FONTS["button"],
                                         bg=WOTLK_COLORS["btn_dark_bg"],
                                         fg=WOTLK_COLORS["text_parchment"],
                                         activebackground=WOTLK_COLORS["btn_dark_hover"],
                                         activeforeground=WOTLK_COLORS["text_gold"],
                                         relief="flat",
                                         bd=0,
                                         padx=16,
                                         pady=8,
                                         cursor="hand2",
                                         state=tk.DISABLED,
                                         command=self.start_update_all)
        self.update_all_btn.pack(side=tk.LEFT, padx=4)

        backup_btn = tk.Button(left_actions,
                                text="Open Backup Folder",
                                font=WOTLK_FONTS["button"],
                                bg=WOTLK_COLORS["btn_dark_bg"],
                                fg=WOTLK_COLORS["text_parchment"],
                                activebackground=WOTLK_COLORS["btn_dark_hover"],
                                activeforeground=WOTLK_COLORS["text_gold"],
                                relief="flat",
                                bd=0,
                                padx=16,
                                pady=8,
                                cursor="hand2",
                                command=self.open_backup_folder)
        backup_btn.pack(side=tk.LEFT, padx=4)

        # Right side - filters
        right_filters = tk.Frame(action_frame, bg=WOTLK_COLORS["bg_dark"])
        right_filters.pack(side=tk.RIGHT)

        # Show other addons checkbox
        self.show_other_cb = tk.Checkbutton(right_filters,
                                             text="Show Other Addons (not in repo)",
                                             variable=self.show_other_var,
                                             font=WOTLK_FONTS["body"],
                                             bg=WOTLK_COLORS["bg_dark"],
                                             fg=WOTLK_COLORS["text_parchment"],
                                             activebackground=WOTLK_COLORS["bg_dark"],
                                             activeforeground=WOTLK_COLORS["text_gold"],
                                             selectcolor=WOTLK_COLORS["bg_medium"],
                                             relief="flat",
                                             bd=0,
                                             highlightthickness=0,
                                             cursor="hand2",
                                             command=self.toggle_other_addons)
        self.show_other_cb.pack(side=tk.LEFT, padx=(0, 20))

        # Filter dropdown
        filter_label = tk.Label(right_filters,
                                 text="View:",
                                 font=WOTLK_FONTS["body"],
                                 fg=WOTLK_COLORS["text_gold"],
                                 bg=WOTLK_COLORS["bg_dark"])
        filter_label.pack(side=tk.LEFT, padx=(0, 5))

        self.filter_var = tk.StringVar(value="All")
        self.filter_combo = ttk.Combobox(right_filters,
                                          textvariable=self.filter_var,
                                          width=16,
                                          state="readonly",
                                          values=["All", "Repo Addons Only", "Other Addons Only", "Updates Available"],
                                          style="WotLK.TCombobox")
        self.filter_combo.pack(side=tk.LEFT)
        self.filter_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_filter())

        # ===== PROGRESS & STATUS BAR =====
        status_frame = tk.Frame(main_frame, bg=WOTLK_COLORS["bg_dark"])
        status_frame.pack(fill=tk.X, pady=(5, 10))

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame,
                                             variable=self.progress_var,
                                             maximum=100,
                                             mode='determinate',
                                             style="WotLK.Horizontal.TProgressbar")
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 15))

        self.status_var = tk.StringVar(value="Ready. Select your WoW Interface/AddOns folder.")
        self.status_label = tk.Label(status_frame,
                                      textvariable=self.status_var,
                                      font=WOTLK_FONTS["status"],
                                      fg=WOTLK_COLORS["text_gray"],
                                      bg=WOTLK_COLORS["bg_dark"])
        self.status_label.pack(side=tk.LEFT)

        # ===== ADDON LIST =====
        list_container = tk.Frame(main_frame, bg=WOTLK_COLORS["bg_medium"],
                                   highlightbackground=WOTLK_COLORS["border_gold"],
                                   highlightthickness=1)
        list_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        list_inner = tk.Frame(list_container, bg=WOTLK_COLORS["bg_medium"])
        list_inner.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)

        # Treeview for addons - with Category column
        columns = ("category", "name", "local_version", "remote_version", "status", "actions")
        self.tree = ttk.Treeview(list_inner,
                                  columns=columns,
                                  show="headings",
                                  selectmode="extended",
                                  style="WotLK.Treeview")

        self.tree.heading("category", text="Category")
        self.tree.heading("name", text="Addon Name")
        self.tree.heading("local_version", text="Local Version")
        self.tree.heading("remote_version", text="Remote Version")
        self.tree.heading("status", text="Status")
        self.tree.heading("actions", text="Action")

        self.tree.column("category", width=130, minwidth=110, anchor=tk.CENTER)
        self.tree.column("name", width=280, minwidth=180)
        self.tree.column("local_version", width=120, minwidth=90, anchor=tk.CENTER)
        self.tree.column("remote_version", width=120, minwidth=90, anchor=tk.CENTER)
        self.tree.column("status", width=180, minwidth=130, anchor=tk.CENTER)
        self.tree.column("actions", width=100, minwidth=80, anchor=tk.CENTER)

        # Scrollbars
        vsb = ttk.Scrollbar(list_inner, orient="vertical", command=self.tree.yview, style="WotLK.Vertical.TScrollbar")
        hsb = ttk.Scrollbar(list_inner, orient="horizontal", command=self.tree.xview, style="WotLK.Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        list_inner.grid_rowconfigure(0, weight=1)
        list_inner.grid_columnconfigure(0, weight=1)

        # Bind double-click for update
        self.tree.bind("<Double-1>", self.on_double_click)

        # Context menu
        self.context_menu = tk.Menu(self.root, tearoff=0,
                                     bg=WOTLK_COLORS["bg_medium"],
                                     fg=WOTLK_COLORS["text_parchment"],
                                     activebackground=WOTLK_COLORS["select_bg"],
                                     activeforeground=WOTLK_COLORS["select_fg"],
                                     bd=1,
                                     relief="solid",
                                     font=WOTLK_FONTS["body"])
        self.context_menu.add_command(label="Update Selected", command=self.update_selected)
        self.context_menu.add_command(label="Install Selected", command=self.install_selected)
        self.context_menu.add_command(label="Backup Selected", command=self.backup_selected)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Open Folder", command=self.open_addon_folder)
        self.tree.bind("<Button-3>", self.show_context_menu)

        # Configure row tags for status colors
        self.tree.tag_configure("update_available",
                                 background=WOTLK_COLORS["status_update_bg"],
                                 foreground=WOTLK_COLORS["status_update_fg"])
        self.tree.tag_configure("up_to_date",
                                 background=WOTLK_COLORS["status_uptodate_bg"],
                                 foreground=WOTLK_COLORS["status_uptodate_fg"])
        self.tree.tag_configure("not_installed",
                                 background=WOTLK_COLORS["status_notinstalled_bg"],
                                 foreground=WOTLK_COLORS["status_notinstalled_fg"])
        self.tree.tag_configure("newer",
                                 background=WOTLK_COLORS["status_newer_bg"],
                                 foreground=WOTLK_COLORS["status_newer_fg"])
        self.tree.tag_configure("other_addon",
                                 background=WOTLK_COLORS["status_other_bg"],
                                 foreground=WOTLK_COLORS["status_other_fg"])
        self.tree.tag_configure("cannot_check",
                                 background=WOTLK_COLORS["status_cannot_bg"],
                                 foreground=WOTLK_COLORS["status_cannot_fg"])

        # ===== STATS BAR =====
        stats_frame = tk.Frame(main_frame, bg=WOTLK_COLORS["bg_dark"])
        stats_frame.pack(fill=tk.X, pady=(5, 0))

        self.stats_var = tk.StringVar(value="No addons scanned")
        self.stats_label = tk.Label(stats_frame,
                                     textvariable=self.stats_var,
                                     font=WOTLK_FONTS["status"],
                                     fg=WOTLK_COLORS["text_gray"],
                                     bg=WOTLK_COLORS["bg_dark"])
        self.stats_label.pack(side=tk.LEFT)

    def load_saved_path(self):
        """Load saved WoW addons path if exists."""
        path = self.config.get("wow_addons_path", "")
        if path and os.path.exists(path):
            self.folder_var.set(path)
            self.status_var.set(f"Loaded saved path: {path}")

    def browse_folder(self):
        """Browse for WoW addons folder."""
        initial_dir = self.folder_var.get() or os.path.expanduser("~")
        folder = filedialog.askdirectory(initialdir=initial_dir, title="Select WoW Interface/AddOns Folder")
        if folder:
            self.folder_var.set(folder)

    def save_folder_path(self):
        """Save the WoW addons folder path."""
        path = self.folder_var.get().strip()
        if not path:
            messagebox.showwarning("Warning", "Please select a folder first.")
            return

        if not os.path.exists(path):
            messagebox.showwarning("Warning", "The selected path does not exist.")
            return

        self.config["wow_addons_path"] = path
        save_config(self.config)
        messagebox.showinfo("Saved", "WoW addons folder path saved successfully!")
        self.status_var.set(f"Path saved: {path}")

    def toggle_other_addons(self):
        """Toggle visibility of other addons (not in repo)."""
        self.config["show_other_addons"] = self.show_other_var.get()
        save_config(self.config)
        self.apply_filter()

    def start_check_updates(self):
        """Start checking for updates in background thread."""
        if self.is_checking:
            return

        path = self.folder_var.get().strip()
        if not path or not os.path.exists(path):
            messagebox.showwarning("Warning", "Please select a valid WoW addons folder first.")
            return

        self.is_checking = True
        self.check_btn.config(state=tk.DISABLED, text="Checking...")
        self.check_btn.config(bg=WOTLK_COLORS["bg_light"], fg=WOTLK_COLORS["text_gray"])
        self.update_all_btn.config(state=tk.DISABLED)
        self.progress_var.set(0)
        self.status_var.set("Scanning local addons...")

        thread = threading.Thread(target=self.check_updates_worker, daemon=True)
        thread.start()

    def check_updates_worker(self):
        """Background worker to check for updates."""
        try:
            path = self.folder_var.get()

            # Step 1: Scan local addons
            self.root.after(0, lambda: self.status_var.set("Scanning local addons..."))
            self.root.after(0, lambda: self.progress_var.set(10))
            self.local_addons = scan_local_addons(path)

            # Step 2: Fetch remote addons list
            self.root.after(0, lambda: self.status_var.set("Fetching remote addon list..."))
            self.root.after(0, lambda: self.progress_var.set(30))
            self.remote_addons = fetch_remote_addons()

            # Create lookup dicts
            remote_dict = {a["folder_name"]: a for a in self.remote_addons}
            local_dict = {a["folder_name"]: a for a in self.local_addons}

            # Step 3: Compare versions for repo addons
            self.root.after(0, lambda: self.status_var.set("Checking versions..."))
            self.root.after(0, lambda: self.progress_var.set(50))

            self.addon_status = []
            repo_folders = list(remote_dict.keys())
            total_repo = len(repo_folders)

            for i, folder_name in enumerate(repo_folders):
                remote = remote_dict[folder_name]
                local = local_dict.get(folder_name)

                if local:
                    # Installed - check version
                    local_ver = local.get("version", "Unknown")
                    toc_content = fetch_remote_toc_content(folder_name)
                    remote_ver = parse_version_from_toc(toc_content) or "Unknown"

                    if remote_ver != "Unknown" and local_ver != "Unknown":
                        cmp = compare_versions(local_ver, remote_ver)
                        if cmp < 0:
                            status = "Update Available"
                            action = "Update"
                        elif cmp > 0:
                            status = "Newer than Remote"
                            action = "—"
                        else:
                            status = "Up to Date"
                            action = "—"
                    else:
                        status = "Cannot Check Version"
                        action = "—"
                else:
                    # Not installed
                    toc_content = fetch_remote_toc_content(folder_name)
                    remote_ver = parse_version_from_toc(toc_content) or "Available"
                    local_ver = "Not Installed"
                    status = "Not Installed"
                    action = "Install"

                display_name = local.get("title") if local else folder_name

                self.addon_status.append({
                    "folder_name": folder_name,
                    "display_name": display_name or folder_name,
                    "local_version": local_ver,
                    "remote_version": remote_ver,
                    "status": status,
                    "action": action,
                    "category": "Repo Addon",
                    "local_data": local,
                    "remote_data": remote
                })

                progress = 50 + (i + 1) / max(total_repo, 1) * 30
                self.root.after(0, lambda p=progress: self.progress_var.set(p))

            # Step 4: Add other installed addons (not in repo)
            self.root.after(0, lambda: self.status_var.set("Scanning other addons..."))
            self.root.after(0, lambda: self.progress_var.set(85))

            other_addons = [a for a in self.local_addons if a["folder_name"] not in remote_dict]
            for local in other_addons:
                self.addon_status.append({
                    "folder_name": local["folder_name"],
                    "display_name": local.get("title") or local["folder_name"],
                    "local_version": local.get("version", "Unknown"),
                    "remote_version": "N/A",
                    "status": "Not in Repository",
                    "action": "—",
                    "category": "Other Addon",
                    "local_data": local,
                    "remote_data": None
                })

            self.root.after(0, lambda: self.progress_var.set(100))
            self.root.after(0, self.on_check_complete)

        except Exception as e:
            self.root.after(0, lambda: self.on_check_error(str(e)))

    def on_check_complete(self):
        """Called when update check completes."""
        self.is_checking = False
        self.check_btn.config(state=tk.NORMAL, text="Check for Updates")
        self.check_btn.config(bg=WOTLK_COLORS["btn_gold_bg"], fg=WOTLK_COLORS["bg_dark"])
        self.update_all_btn.config(state=tk.NORMAL)
        self.progress_var.set(100)
        self.status_var.set("Update check complete.")

        self.apply_filter()
        self.update_stats()

    def on_check_error(self, error):
        """Called when update check fails."""
        self.is_checking = False
        self.check_btn.config(state=tk.NORMAL, text="Check for Updates")
        self.check_btn.config(bg=WOTLK_COLORS["btn_gold_bg"], fg=WOTLK_COLORS["bg_dark"])
        self.progress_var.set(0)
        self.status_var.set(f"Error: {error}")
        messagebox.showerror("Error", f"Failed to check for updates:\n{error}")

    def apply_filter(self):
        """Apply the current filter to the addon list."""
        filter_val = self.filter_var.get()
        show_other = self.show_other_var.get()

        # Base filter
        if filter_val == "All":
            self.filtered_status = self.addon_status
        elif filter_val == "Repo Addons Only":
            self.filtered_status = [a for a in self.addon_status if a["category"] == "Repo Addon"]
        elif filter_val == "Other Addons Only":
            self.filtered_status = [a for a in self.addon_status if a["category"] == "Other Addon"]
        elif filter_val == "Updates Available":
            self.filtered_status = [a for a in self.addon_status if a["action"] in ("Update", "Install")]

        # Additional filter: hide other addons if checkbox unchecked
        if not show_other:
            self.filtered_status = [a for a in self.filtered_status if a["category"] == "Repo Addon"]

        self.refresh_tree()

    def refresh_tree(self):
        """Refresh the addon tree view."""
        for item in self.tree.get_children():
            self.tree.delete(item)

        for addon in self.filtered_status:
            # Determine tag based on status
            tag = "other_addon"  # default
            if addon["status"] == "Update Available":
                tag = "update_available"
            elif addon["status"] == "Up to Date":
                tag = "up_to_date"
            elif addon["status"] == "Not Installed":
                tag = "not_installed"
            elif addon["status"] == "Newer than Remote":
                tag = "newer"
            elif addon["status"] == "Cannot Check Version":
                tag = "cannot_check"

            self.tree.insert("", "end", values=(
                addon["category"],
                addon["display_name"],
                addon["local_version"],
                addon["remote_version"],
                addon["status"],
                addon["action"]
            ), tags=(tag,))

    def update_stats(self):
        """Update statistics display."""
        total = len(self.addon_status)
        repo_count = sum(1 for a in self.addon_status if a["category"] == "Repo Addon")
        other_count = sum(1 for a in self.addon_status if a["category"] == "Other Addon")
        updates = sum(1 for a in self.addon_status if a["action"] == "Update")
        installs = sum(1 for a in self.addon_status if a["action"] == "Install")
        uptodate = sum(1 for a in self.addon_status if a["status"] == "Up to Date")
        newer = sum(1 for a in self.addon_status if a["status"] == "Newer than Remote")
        cannot_check = sum(1 for a in self.addon_status if a["status"] == "Cannot Check Version")
        not_in_repo = sum(1 for a in self.addon_status if a["status"] == "Not in Repository")

        stats = (f"Total: {total}  |  Repo Addons: {repo_count}  |  Other Addons: {other_count}  |  "
                 f"Updates: {updates}  |  Install: {installs}  |  Up to Date: {uptodate}  |  "
                 f"Newer Local: {newer}  |  Cannot Check: {cannot_check}  |  Not in Repo: {not_in_repo}")
        self.stats_var.set(stats)

    def on_double_click(self, event):
        """Handle double-click on addon."""
        item = self.tree.selection()
        if item:
            addon = self.get_addon_from_item(item[0])
            if addon and addon["action"] in ("Update", "Install"):
                self.start_update([addon])

    def show_context_menu(self, event):
        """Show context menu on right-click."""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)

    def get_addon_from_item(self, item):
        """Get addon data from tree item."""
        index = self.tree.index(item)
        if 0 <= index < len(self.filtered_status):
            return self.filtered_status[index]
        return None

    def get_selected_addons(self):
        """Get selected addons from tree."""
        selected = []
        for item in self.tree.selection():
            addon = self.get_addon_from_item(item)
            if addon:
                selected.append(addon)
        return selected

    def update_selected(self):
        """Update selected addons (for already installed)."""
        selected = self.get_selected_addons()
        updatable = [a for a in selected if a["action"] == "Update"]

        if not updatable:
            messagebox.showinfo("Info", "No selected addons can be updated (only 'Update' action).")
            return

        self.start_update(updatable)

    def install_selected(self):
        """Install selected addons (not installed yet)."""
        selected = self.get_selected_addons()
        installable = [a for a in selected if a["action"] == "Install"]

        if not installable:
            messagebox.showinfo("Info", "No selected addons can be installed (only 'Install' action).")
            return

        self.start_update(installable)

    def start_update_all(self):
        """Update all visible addons that need it."""
        updatable = [a for a in self.filtered_status if a["action"] in ("Update", "Install")]

        if not updatable:
            messagebox.showinfo("Info", "No addons need updating/installing in current view.")
            return

        if messagebox.askyesno("Confirm", f"Update/Install {len(updatable)} addon(s)?"):
            self.start_update(updatable)

    def start_update(self, addons_to_update):
        """Start updating addons in background thread."""
        if self.is_updating:
            return

        self.is_updating = True
        self.check_btn.config(state=tk.DISABLED)
        self.update_all_btn.config(state=tk.DISABLED)
        self.progress_var.set(0)

        thread = threading.Thread(target=self.update_worker, args=(addons_to_update,), daemon=True)
        thread.start()

    def update_worker(self, addons_to_update):
        """Background worker to update addons."""
        try:
            path = self.folder_var.get()
            total = len(addons_to_update)

            for i, addon in enumerate(addons_to_update):
                folder_name = addon["folder_name"]
                action = addon["action"]

                self.root.after(0, lambda f=folder_name, a=action: self.status_var.set(f"{'Installing' if a == 'Install' else 'Updating'} {f}..."))
                self.root.after(0, lambda i=i, t=total: self.progress_var.set((i / t) * 100))

                dest_path = os.path.join(path, folder_name)

                # Backup if updating existing
                if action == "Update" and os.path.exists(dest_path):
                    backup_path = backup_addon(folder_name, path)
                    if backup_path:
                        self.root.after(0, lambda f=folder_name, b=backup_path: self.status_var.set(f"Backed up {f}"))

                # Download only this addon's files
                if download_addon_files(folder_name, path):
                    self.root.after(0, lambda f=folder_name, a=action: self.status_var.set(f"Successfully {'installed' if a == 'Install' else 'updated'} {f}"))
                else:
                    self.root.after(0, lambda f=folder_name, a=action: self.status_var.set(f"Failed to {'install' if a == 'Install' else 'update'} {f}"))

                # Update status in main list
                for a in self.addon_status:
                    if a["folder_name"] == folder_name:
                        if action == "Update":
                            a["local_version"] = a["remote_version"]
                            a["status"] = "Up to Date"
                            a["action"] = "—"
                        elif action == "Install":
                            a["local_version"] = a["remote_version"]
                            a["status"] = "Up to Date"
                            a["action"] = "—"
                        break

            self.root.after(0, self.on_update_complete)

        except Exception as e:
            self.root.after(0, lambda: self.on_update_error(str(e)))

    def on_update_complete(self):
        """Called when update completes."""
        self.is_updating = False
        self.check_btn.config(state=tk.NORMAL)
        self.update_all_btn.config(state=tk.NORMAL)
        self.progress_var.set(100)
        self.status_var.set("Update complete.")
        self.apply_filter()
        self.update_stats()
        messagebox.showinfo("Complete", "Addon update process finished!")

    def on_update_error(self, error):
        """Called when update fails."""
        self.is_updating = False
        self.check_btn.config(state=tk.NORMAL)
        self.update_all_btn.config(state=tk.NORMAL)
        self.progress_var.set(0)
        self.status_var.set(f"Error: {error}")
        messagebox.showerror("Error", f"Update failed:\n{error}")

    def backup_selected(self):
        """Backup selected addons."""
        selected = self.get_selected_addons()
        if not selected:
            return

        path = self.folder_var.get()
        backed_up = 0

        for addon in selected:
            if addon["local_data"]:
                folder_name = addon["folder_name"]
                backup_path = backup_addon(folder_name, path)
                if backup_path:
                    backed_up += 1

        if backed_up > 0:
            messagebox.showinfo("Backup Complete", f"Backed up {backed_up} addon(s).")
        else:
            messagebox.showinfo("Info", "No installed addons selected for backup.")

    def open_addon_folder(self):
        """Open selected addon folder in Explorer."""
        selected = self.get_selected_addons()
        if not selected:
            return

        path = self.folder_var.get()
        for addon in selected:
            folder_path = os.path.join(path, addon["folder_name"])
            if os.path.exists(folder_path):
                os.startfile(folder_path)
                break

    def open_backup_folder(self):
        """Open backup folder in Explorer."""
        backup_dir = os.path.join(os.path.dirname(__file__), BACKUP_FOLDER)
        os.makedirs(backup_dir, exist_ok=True)
        os.startfile(backup_dir)


def main():
    root = tk.Tk()
    app = WoWAddonUpdater(root)
    root.mainloop()


if __name__ == "__main__":
    main()