"""
Folder Encryption Utilities

This module handles folder compression and extraction only.
Encryption and digital signatures are intentionally handled
outside this module to keep responsibilities clean and reusable.
"""

import io
import os
import zipfile


def zip_folder(folder_path: str) -> bytes:
    """
    Compresses a folder into a ZIP archive stored in memory.

    This function walks through the folder structure and adds
    all files to an in-memory ZIP file, preserving relative paths.
    It returns the ZIP archive as raw bytes.
    """

    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zipf:
        for root, _, files in os.walk(folder_path):
            for file in files:
                full_path = os.path.join(root, file)

                # Store relative paths so folder structure is preserved
                arcname = os.path.relpath(full_path, folder_path)
                zipf.write(full_path, arcname)

    # Move cursor back to the start before reading
    zip_buffer.seek(0)
    return zip_buffer.read()


def unzip_folder(zip_bytes: bytes, output_folder: str):
    """
    Extracts ZIP archive bytes into a target folder.

    This is the reverse operation of zip_folder().
    It recreates the original folder structure and files.
    """

    os.makedirs(output_folder, exist_ok=True)

    zip_buffer = io.BytesIO(zip_bytes)

    with zipfile.ZipFile(zip_buffer, "r") as zipf:
        zipf.extractall(output_folder)
