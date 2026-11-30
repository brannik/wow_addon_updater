#!/usr/bin/env python3
"""
WoW 3.3.5a WotLK Theme for the Addon Updater
Provides custom colors, fonts, and ttk styles matching the WotLK UI aesthetic.
"""

import tkinter as tk
from tkinter import ttk
import os
import sys


# ============================================================================
# WOTLK COLOR PALETTE
# ============================================================================

# Main colors from WotLK UI
WOTLK_COLORS = {
    # Background colors
    "bg_dark": "#1a1a2e",           # Very dark blue-black (main window bg)
    "bg_medium": "#2d2d44",         # Dark blue-gray (panel bg)
    "bg_light": "#3d3d5c",          # Medium blue-gray (input bg)
    "bg_parchment": "#f5e6c8",      # Parchment/cream (text areas)
    "bg_parchment_dark": "#e8d4b0", # Darker parchment

    # Border colors
    "border_gold": "#c9a84c",       # Gold border (primary)
    "border_gold_dark": "#a68a3a",  # Darker gold
    "border_bronze": "#8b6b3a",     # Bronze border
    "border_dark": "#1a1a2e",       # Dark border

    # Text colors
    "text_gold": "#ffd700",         # Bright gold (headers, important text)
    "text_gold_dim": "#c9a84c",     # Dimmed gold
    "text_white": "#ffffff",        # White text
    "text_parchment": "#f5e6c8",    # Parchment text on dark bg
    "text_dark": "#2d2d2d",         # Dark text on light bg
    "text_gray": "#a0a0a0",         # Gray text
    "text_red": "#ff4444",          # Red (errors, warnings)
    "text_green": "#44ff44",        # Green (success)
    "text_blue": "#44aaff",         # Blue (info)

    # Button colors
    "btn_gold_bg": "#c9a84c",       # Gold button background
    "btn_gold_hover": "#e8c56d",    # Gold button hover
    "btn_gold_active": "#a68a3a",   # Gold button pressed
    "btn_dark_bg": "#2d2d44",       # Dark button background
    "btn_dark_hover": "#3d3d5c",    # Dark button hover
    "btn_dark_active": "#1a1a2e",   # Dark button pressed
    "btn_red_bg": "#8b2e2e",        # Red button (danger)
    "btn_red_hover": "#aa3a3a",     # Red button hover

    # Status colors (for treeview rows)
    "status_update_bg": "#3d2e1a",      # Dark gold-brown (update available)
    "status_update_fg": "#ffd700",      # Gold text
    "status_uptodate_bg": "#1a3d1a",    # Dark green (up to date)
    "status_uptodate_fg": "#44ff44",    # Green text
    "status_notinstalled_bg": "#3d1a1a", # Dark red (not installed)
    "status_notinstalled_fg": "#ff6666", # Red text
    "status_newer_bg": "#1a2e3d",        # Dark blue (newer local)
    "status_newer_fg": "#44aaff",        # Blue text
    "status_other_bg": "#2d2d2d",        # Dark gray (other addons)
    "status_other_fg": "#a0a0a0",        # Gray text
    "status_cannot_bg": "#3d2e00",       # Dark amber (cannot check)
    "status_cannot_fg": "#ffaa00",       # Amber text

    # Progress bar
    "progress_bg": "#1a1a2e",
    "progress_trough": "#2d2d44",
    "progress_bar": "#c9a84c",

    # Scrollbar
    "scroll_bg": "#2d2d44",
    "scroll_thumb": "#c9a84c",
    "scroll_thumb_hover": "#e8c56d",

    # Selection
    "select_bg": "#c9a84c",         # Gold selection
    "select_fg": "#1a1a2e",         # Dark text on selection
    "select_inactive_bg": "#4a4a6a", # Inactive selection

    # Tooltip
    "tooltip_bg": "#1a1a2e",
    "tooltip_fg": "#f5e6c8",
    "tooltip_border": "#c9a84c",
}


# ============================================================================
# FONTS
# ============================================================================

# WoW uses fonts like: Friz Quadrata, Morpheus, Arial Narrow
# We'll use system fonts that approximate the feel
WOTLK_FONTS = {
    "header_large": ("Georgia", 14, "bold"),        # Main titles
    "header_medium": ("Georgia", 11, "bold"),       # Section headers
    "header_small": ("Georgia", 10, "bold"),        # Small headers
    "body": ("Segoe UI", 9),                        # Body text
    "body_bold": ("Segoe UI", 9, "bold"),           # Bold body
    "mono": ("Consolas", 9),                        # Monospace (versions)
    "mono_small": ("Consolas", 8),                  # Small monospace
    "button": ("Segoe UI", 9, "bold"),              # Buttons
    "status": ("Segoe UI", 8),                      # Status bar
}


# ============================================================================
# THEME APPLICATION
# ============================================================================

def apply_wotlk_theme(root):
    """Apply the WotLK theme to the entire application."""
    style = ttk.Style()

    # Use 'clam' as base for maximum customizability
    style.theme_use('clam')

    c = WOTLK_COLORS
    f = WOTLK_FONTS

    # Configure root window
    root.configure(bg=c["bg_dark"])

    # ============================================================
    # FRAMES & LABELFRAMES
    # ============================================================
    style.configure("WotLK.TFrame", background=c["bg_dark"])
    style.configure("WotLK.TLabelframe",
                    background=c["bg_dark"],
                    borderwidth=2,
                    relief="solid",
                    bordercolor=c["border_gold"])
    style.configure("WotLK.TLabelframe.Label",
                    background=c["bg_dark"],
                    foreground=c["text_gold"],
                    font=f["header_medium"])

    # ============================================================
    # LABELS
    # ============================================================
    style.configure("WotLK.TLabel",
                    background=c["bg_dark"],
                    foreground=c["text_parchment"],
                    font=f["body"])
    style.configure("WotLK.Header.TLabel",
                    background=c["bg_dark"],
                    foreground=c["text_gold"],
                    font=f["header_large"])
    style.configure("WotLK.SubHeader.TLabel",
                    background=c["bg_dark"],
                    foreground=c["text_gold_dim"],
                    font=f["header_medium"])
    style.configure("WotLK.Status.TLabel",
                    background=c["bg_dark"],
                    foreground=c["text_gray"],
                    font=f["status"])

    # ============================================================
    # ENTRY & COMBOLBOX
    # ============================================================
    style.configure("WotLK.TEntry",
                    fieldbackground=c["bg_light"],
                    foreground=c["text_white"],
                    bordercolor=c["border_gold"],
                    lightcolor=c["border_gold"],
                    darkcolor=c["border_gold"],
                    insertcolor=c["text_gold"],
                    font=f["body"])
    style.map("WotLK.TEntry",
              bordercolor=[("focus", c["text_gold"]), ("!focus", c["border_gold"])])

    style.configure("WotLK.TCombobox",
                    fieldbackground=c["bg_light"],
                    foreground=c["text_white"],
                    background=c["bg_medium"],
                    bordercolor=c["border_gold"],
                    arrowcolor=c["text_gold"],
                    font=f["body"])
    style.map("WotLK.TCombobox",
              fieldbackground=[("readonly", c["bg_light"])],
              foreground=[("readonly", c["text_white"])])

    # Combobox dropdown (requires option_add for tk.Listbox)
    root.option_add("*TCombobox*Listbox.background", c["bg_medium"])
    root.option_add("*TCombobox*Listbox.foreground", c["text_parchment"])
    root.option_add("*TCombobox*Listbox.selectBackground", c["select_bg"])
    root.option_add("*TCombobox*Listbox.selectForeground", c["select_fg"])
    root.option_add("*TCombobox*Listbox.font", f["body"])

    # ============================================================
    # BUTTONS
    # ============================================================
    # Primary gold button (Accent)
    style.configure("WotLK.Accent.TButton",
                    background=c["btn_gold_bg"],
                    foreground=c["bg_dark"],
                    bordercolor=c["border_gold_dark"],
                    focuscolor=c["text_gold"],
                    font=f["button"],
                    padding=(12, 6))
    style.map("WotLK.Accent.TButton",
              background=[("active", c["btn_gold_hover"]),
                          ("pressed", c["btn_gold_active"]),
                          ("disabled", c["bg_light"])],
              foreground=[("disabled", c["text_gray"])],
              bordercolor=[("focus", c["text_gold"])])

    # Secondary dark button
    style.configure("WotLK.Secondary.TButton",
                    background=c["btn_dark_bg"],
                    foreground=c["text_parchment"],
                    bordercolor=c["border_bronze"],
                    focuscolor=c["text_gold"],
                    font=f["button"],
                    padding=(10, 5))
    style.map("WotLK.Secondary.TButton",
              background=[("active", c["btn_dark_hover"]),
                          ("pressed", c["btn_dark_active"]),
                          ("disabled", c["bg_light"])],
              foreground=[("disabled", c["text_gray"])])

    # Danger button (red)
    style.configure("WotLK.Danger.TButton",
                    background=c["btn_red_bg"],
                    foreground=c["text_white"],
                    bordercolor=c["border_bronze"],
                    focuscolor=c["text_red"],
                    font=f["button"],
                    padding=(10, 5))
    style.map("WotLK.Danger.TButton",
              background=[("active", c["btn_red_hover"]),
                          ("pressed", "#6b1e1e"),
                          ("disabled", c["bg_light"])],
              foreground=[("disabled", c["text_gray"])])

    # Small button for toolbar
    style.configure("WotLK.Small.TButton",
                    background=c["btn_dark_bg"],
                    foreground=c["text_parchment"],
                    bordercolor=c["border_bronze"],
                    font=("Segoe UI", 8, "bold"),
                    padding=(6, 3))
    style.map("WotLK.Small.TButton",
              background=[("active", c["btn_dark_hover"]),
                          ("pressed", c["btn_dark_active"])])

    # ============================================================
    # CHECKBUTTON & RADIOBUTTON
    # ============================================================
    style.configure("WotLK.TCheckbutton",
                    background=c["bg_dark"],
                    foreground=c["text_parchment"],
                    font=f["body"],
                    focuscolor=c["text_gold"])
    style.map("WotLK.TCheckbutton",
              background=[("active", c["bg_dark"])],
              foreground=[("active", c["text_gold"])])

    style.configure("WotLK.TRadiobutton",
                    background=c["bg_dark"],
                    foreground=c["text_parchment"],
                    font=f["body"],
                    focuscolor=c["text_gold"])

    # ============================================================
    # PROGRESSBAR
    # ============================================================
    style.configure("WotLK.Horizontal.TProgressbar",
                    background=c["progress_bar"],
                    troughcolor=c["progress_trough"],
                    bordercolor=c["border_gold"],
                    lightcolor=c["progress_bar"],
                    darkcolor=c["progress_bar"],
                    thickness=18)

    # ============================================================
    # TREEVIEW (Main addon list)
    # ============================================================
    style.configure("WotLK.Treeview",
                    background=c["bg_medium"],
                    foreground=c["text_parchment"],
                    fieldbackground=c["bg_medium"],
                    bordercolor=c["border_gold"],
                    font=f["body"],
                    rowheight=26)
    style.configure("WotLK.Treeview.Heading",
                    background=c["bg_dark"],
                    foreground=c["text_gold"],
                    bordercolor=c["border_gold"],
                    font=f["header_small"],
                    relief="flat",
                    padding=(8, 6))
    style.map("WotLK.Treeview.Heading",
              background=[("active", c["bg_medium"])],
              foreground=[("active", c["text_gold"])])
    style.map("WotLK.Treeview",
              background=[("selected", c["select_bg"])],
              foreground=[("selected", c["select_fg"])])

    # Treeview scrollbar
    style.configure("WotLK.Vertical.TScrollbar",
                    background=c["scroll_bg"],
                    troughcolor=c["bg_dark"],
                    bordercolor=c["border_dark"],
                    arrowcolor=c["text_gold"],
                    darkcolor=c["scroll_thumb"],
                    lightcolor=c["scroll_thumb"])
    style.map("WotLK.Vertical.TScrollbar",
              background=[("active", c["scroll_thumb_hover"])])

    style.configure("WotLK.Horizontal.TScrollbar",
                    background=c["scroll_bg"],
                    troughcolor=c["bg_dark"],
                    bordercolor=c["border_dark"],
                    arrowcolor=c["text_gold"],
                    darkcolor=c["scroll_thumb"],
                    lightcolor=c["scroll_thumb"])
    style.map("WotLK.Horizontal.TScrollbar",
              background=[("active", c["scroll_thumb_hover"])])

    # ============================================================
    # SEPARATOR
    # ============================================================
    style.configure("WotLK.TSeparator",
                    background=c["border_gold"])

    # ============================================================
    # NOTEBOOK (Tabs)
    # ============================================================
    style.configure("WotLK.TNotebook",
                    background=c["bg_dark"],
                    bordercolor=c["border_gold"],
                    tabmargins=(2, 5, 2, 0))
    style.configure("WotLK.TNotebook.Tab",
                    background=c["bg_medium"],
                    foreground=c["text_parchment"],
                    bordercolor=c["border_bronze"],
                    font=f["body_bold"],
                    padding=(16, 6))
    style.map("WotLK.TNotebook.Tab",
              background=[("selected", c["bg_dark"]),
                          ("active", c["btn_dark_hover"])],
              foreground=[("selected", c["text_gold"]),
                          ("active", c["text_gold"])])

    return style


def set_window_icon(root, icon_path=None):
    """Set the window and taskbar icon."""
    if icon_path and os.path.exists(icon_path):
        try:
            # For .ico files
            if icon_path.lower().endswith('.ico'):
                root.iconbitmap(icon_path)
            else:
                # For .png files (convert to PhotoImage)
                img = tk.PhotoImage(file=icon_path)
                root.iconphoto(True, img)
            return True
        except Exception as e:
            print(f"Failed to load icon: {e}")
    return False


def find_and_set_icon(root):
    """
    Find and set the application icon at runtime.
    Works both in development and PyInstaller bundle.
    Checks for icon.ico, icon.png in multiple locations.
    """
    import sys

    # Possible base paths
    base_paths = []

    if getattr(sys, 'frozen', False):
        # Running as compiled exe - check exe directory first
        base_paths.append(os.path.dirname(sys.executable))
        # Also check _MEIPASS for bundled resources
        try:
            base_paths.append(sys._MEIPASS)
        except Exception:
            pass
    else:
        # Running as script
        base_paths.append(os.path.dirname(os.path.abspath(__file__)))

    # Icon filenames to try (in order of preference)
    icon_names = ["icon.ico", "icon.png"]

    for base_path in base_paths:
        for icon_name in icon_names:
            icon_path = os.path.join(base_path, icon_name)
            if os.path.exists(icon_path):
                if set_window_icon(root, icon_path):
                    print(f"Loaded icon from: {icon_path}")
                    return True

    return False


def create_tooltip(widget, text):
    """Create a WoW-style tooltip for a widget."""
    tooltip = None

    def show_tooltip(event):
        nonlocal tooltip
        x, y, _, _ = widget.bbox("insert") if hasattr(widget, 'bbox') else (0, 0, 0, 0)
        x += widget.winfo_rootx() + 25
        y += widget.winfo_rooty() + 25

        tooltip = tk.Toplevel(widget)
        tooltip.wm_overrideredirect(True)
        tooltip.wm_geometry(f"+{x}+{y}")

        label = tk.Label(tooltip,
                         text=text,
                         background=WOTLK_COLORS["tooltip_bg"],
                         foreground=WOTLK_COLORS["tooltip_fg"],
                         font=WOTLK_FONTS["body"],
                         relief="solid",
                         borderwidth=1,
                         highlightbackground=WOTLK_COLORS["tooltip_border"],
                         highlightthickness=1,
                         padx=8, pady=4)
        label.pack()

    def hide_tooltip(event):
        nonlocal tooltip
        if tooltip:
            tooltip.destroy()
            tooltip = None

    widget.bind("<Enter>", show_tooltip)
    widget.bind("<Leave>", hide_tooltip)


# ============================================================================
# CUSTOM WIDGETS
# ============================================================================

class WotLKTitleBar(tk.Frame):
    """Custom title bar with WoW styling."""
    def __init__(self, parent, title="WoW Addon Updater", icon_path=None, **kwargs):
        super().__init__(parent, bg=WOTLK_COLORS["bg_dark"], height=40, **kwargs)
        self.pack(fill=tk.X, side=tk.TOP)
        self.pack_propagate(False)

        # Icon
        if icon_path and os.path.exists(icon_path):
            try:
                if icon_path.lower().endswith('.ico'):
                    # Can't easily show .ico in label, use png for title bar
                    pass
                else:
                    img = tk.PhotoImage(file=icon_path)
                    # Resize if needed
                    if img.width() > 32:
                        img = img.subsample(img.width() // 32)
                    icon_label = tk.Label(self, image=img, bg=WOTLK_COLORS["bg_dark"])
                    icon_label.image = img  # Keep reference
                    icon_label.pack(side=tk.LEFT, padx=(15, 8), pady=4)
            except Exception:
                pass

        # Title text
        title_label = tk.Label(self,
                               text=title,
                               font=WOTLK_FONTS["header_large"],
                               fg=WOTLK_COLORS["text_gold"],
                               bg=WOTLK_COLORS["bg_dark"])
        title_label.pack(side=tk.LEFT, pady=4)

        # Version label
        version_label = tk.Label(self,
                                 text="v1.0.0 | WotLK 3.3.5a",
                                 font=WOTLK_FONTS["mono_small"],
                                 fg=WOTLK_COLORS["text_gray"],
                                 bg=WOTLK_COLORS["bg_dark"])
        version_label.pack(side=tk.LEFT, padx=(10, 0), pady=4)

        # Gold separator line
        sep = tk.Frame(self, bg=WOTLK_COLORS["border_gold"], height=2)
        sep.pack(fill=tk.X, side=tk.BOTTOM)


class WotLKStatusBar(tk.Frame):
    """WoW-style status bar at bottom."""
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=WOTLK_COLORS["bg_dark"], height=28, **kwargs)
        self.pack(fill=tk.X, side=tk.BOTTOM)
        self.pack_propagate(False)

        # Left status text
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = tk.Label(self,
                                      textvariable=self.status_var,
                                      font=WOTLK_FONTS["status"],
                                      fg=WOTLK_COLORS["text_gray"],
                                      bg=WOTLK_COLORS["bg_dark"],
                                      anchor=tk.W)
        self.status_label.pack(side=tk.LEFT, padx=12, pady=4)

        # Right side - version/build info
        self.info_label = tk.Label(self,
                                    text="WoW 3.3.5a Addon Updater",
                                    font=WOTLK_FONTS["mono_small"],
                                    fg=WOTLK_COLORS["text_gray"],
                                    bg=WOTLK_COLORS["bg_dark"])
        self.info_label.pack(side=tk.RIGHT, padx=12, pady=4)

        # Separator line at top
        sep = tk.Frame(self, bg=WOTLK_COLORS["border_gold"], height=1)
        sep.pack(fill=tk.X, side=tk.TOP)

    def set_status(self, text, color=None):
        """Update status text with optional color."""
        self.status_var.set(text)
        if color:
            self.status_label.config(fg=color)
        else:
            self.status_label.config(fg=WOTLK_COLORS["text_gray"])


# ============================================================================
# ICON HANDLING FOR PYINSTALLER
# ============================================================================

def get_resource_path(relative_path):
    """Get absolute path to resource, works for dev and PyInstaller."""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


def setup_exe_icon(icon_filename="icon.ico"):
    """
    Call this at startup to set the exe icon.
    Place your icon.ico in the same folder as the exe (or in resources for PyInstaller).
    """
    import sys

    if getattr(sys, 'frozen', False):
        # Running as compiled exe
        base_path = os.path.dirname(sys.executable)
    else:
        # Running as script
        base_path = os.path.dirname(os.path.abspath(__file__))

    icon_path = os.path.join(base_path, icon_filename)
    return icon_path if os.path.exists(icon_path) else None


if __name__ == "__main__":
    # Demo the theme
    root = tk.Tk()
    root.title("WotLK Theme Demo")
    root.geometry("600x400")

    apply_wotlk_theme(root)

    # Test widgets
    frame = ttk.Frame(root, style="WotLK.TFrame", padding=20)
    frame.pack(fill=tk.BOTH, expand=True)

    ttk.Label(frame, text="WoW 3.3.5a Addon Updater", style="WotLK.Header.TLabel").pack(pady=(0, 10))
    ttk.Label(frame, text="WotLK Themed UI Demo", style="WotLK.SubHeader.TLabel").pack(pady=(0, 20))

    ttk.Button(frame, text="Primary Button (Gold)", style="WotLK.Accent.TButton").pack(pady=5, fill=tk.X)
    ttk.Button(frame, text="Secondary Button (Dark)", style="WotLK.Secondary.TButton").pack(pady=5, fill=tk.X)
    ttk.Button(frame, text="Danger Button (Red)", style="WotLK.Danger.TButton").pack(pady=5, fill=tk.X)

    ttk.Checkbutton(frame, text="Show Other Addons", style="WotLK.TCheckbutton").pack(pady=10, anchor=tk.W)

    # Progress bar
    pb = ttk.Progressbar(frame, style="WotLK.Horizontal.TProgressbar", value=65)
    pb.pack(pady=10, fill=tk.X)

    # Treeview demo
    tree = ttk.Treeview(frame, style="WotLK.Treeview", columns=("name", "status"), show="headings", height=5)
    tree.heading("name", text="Addon")
    tree.heading("status", text="Status")
    tree.column("name", width=200)
    tree.column("status", width=150)
    tree.pack(pady=10, fill=tk.X)

    for i, (name, status) in enumerate([
        ("DBM", "Up to Date"),
        ("AtlasLoot", "Update Available"),
        ("Recount", "Not Installed"),
        ("HealBot", "Newer than Remote"),
    ]):
        tree.insert("", "end", values=(name, status), tags=(status.lower().replace(" ", "_"),))

    # Configure row tags
    tree.tag_configure("up_to_date", background=WOTLK_COLORS["status_uptodate_bg"], foreground=WOTLK_COLORS["status_uptodate_fg"])
    tree.tag_configure("update_available", background=WOTLK_COLORS["status_update_bg"], foreground=WOTLK_COLORS["status_update_fg"])
    tree.tag_configure("not_installed", background=WOTLK_COLORS["status_notinstalled_bg"], foreground=WOTLK_COLORS["status_notinstalled_fg"])
    tree.tag_configure("newer_than_remote", background=WOTLK_COLORS["status_newer_bg"], foreground=WOTLK_COLORS["status_newer_fg"])

    root.mainloop()