"""
GUI File & Folder Picker
Uses a single hidden Tkinter root to avoid blocking issues.
"""

import tkinter as tk
from tkinter import filedialog

# Create ONE hidden root window for the entire program
_root = tk.Tk()
_root.withdraw()
_root.attributes("-topmost", True)  # Bring dialog to front


def pick_file():
    """
    Opens a native file selection dialog.
    Returns the selected file path or None.
    """
    file_path = filedialog.askopenfilename(
        title="Select a file"
    )
    return file_path if file_path else None


def pick_folder():
    """
    Opens a native folder selection dialog.
    Returns the selected folder path or None.
    """
    folder_path = filedialog.askdirectory(
        title="Select a folder"
    )
    return folder_path if folder_path else None
