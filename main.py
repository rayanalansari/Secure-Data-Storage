"""
Secure Backup Tool
Hybrid Encryption System

This tool allows two different users to securely encrypt and decrypt
files and folders using strong cryptography.

Features:
- AES-256-GCM for confidentiality
- RSA digital signatures for integrity and authenticity
- Separate cryptographic keys per user
- Interactive console-based file and folder selection
"""

import os
import struct
from pathlib import Path
from getpass import getpass
from utils.gui_picker import pick_file, pick_folder

# Internal cryptographic modules
from crypto.key_manager import derive_key
from crypto.symmetric import encrypt, decrypt
from crypto.asymmetric import generate_rsa_keys, sign_data, verify_signature
from crypto.folder_encryptor import zip_folder, unzip_folder

# Storage locations
STORAGE_ENC = "storage/encrypted"
STORAGE_DEC = "storage/decrypted"

# Canonical user IDs (IMPORTANT: used for all cryptographic operations)
USERS = {
    "User A": "UserA",
    "User B": "UserB"
}


# ==========================================================
# INTERACTIVE FILE & FOLDER PICKERS
# ==========================================================

def choose_file(start_dir="."):
    """Displays a numbered list of files and returns the selected file path."""
    files = [f for f in Path(start_dir).iterdir() if f.is_file()]

    if not files:
        print("[-] No files found")
        return None

    print("\nSelect a file:")
    for i, file in enumerate(files, 1):
        print(f"[{i}] {file.name}")
    print("[0] Cancel")

    try:
        choice = int(input("Enter choice: ").strip())
        return None if choice == 0 else str(files[choice - 1])
    except (ValueError, IndexError):
        print("[-] Invalid selection")
        return None


def choose_folder(start_dir="."):
    """Displays a numbered list of folders and returns the selected folder path."""
    folders = [f for f in Path(start_dir).iterdir() if f.is_dir()]

    if not folders:
        print("[-] No folders found")
        return None

    print("\nSelect a folder:")
    for i, folder in enumerate(folders, 1):
        print(f"[{i}] {folder.name}")
    print("[0] Cancel")

    try:
        choice = int(input("Enter choice: ").strip())
        return None if choice == 0 else str(folders[choice - 1])
    except (ValueError, IndexError):
        print("[-] Invalid selection")
        return None


# ==========================================================
# FILE ENCRYPTION / DECRYPTION
# ==========================================================

def encrypt_file(user_label: str):
    """Encrypts and digitally signs a single file for the selected user."""
    file_path = pick_file()
    if not file_path:
        return

    user_id = USERS[user_label]
    password = getpass(f"[{user_label}] Enter password: ")
    key = derive_key(password, user_id)

    with open(file_path, "rb") as f:
        plaintext = f.read()

    ciphertext = encrypt(plaintext, key)
    signature = sign_data(ciphertext, user_id)

    os.makedirs(STORAGE_ENC, exist_ok=True)

    tagged_name = f"{Path(file_path).name}__{user_id}.enc"
    output_path = os.path.join(STORAGE_ENC, tagged_name)

    with open(output_path, "wb") as f:
        # Store signature length, signature, then ciphertext
        f.write(struct.pack("I", len(signature)))
        f.write(signature)
        f.write(ciphertext)

    print(f"[+] File encrypted, signed, and saved as {tagged_name}")


def decrypt_file(user_label: str):
    """Verifies signature and decrypts a file for the selected user."""
    file_path = choose_file(STORAGE_ENC)
    if not file_path:
        return

    user_id = USERS[user_label]
    password = getpass(f"[{user_label}] Enter password: ")
    key = derive_key(password, user_id)

    with open(file_path, "rb") as f:
        sig_len = struct.unpack("I", f.read(4))[0]
        signature = f.read(sig_len)
        ciphertext = f.read()

    # Integrity & authenticity check
    if not verify_signature(ciphertext, signature, user_id):
        print("[-] Signature verification failed. File may be tampered with.")
        return

    plaintext = decrypt(ciphertext, key)

    os.makedirs(STORAGE_DEC, exist_ok=True)
    to_remove = f"__{user_id}.enc"
    output_name = Path(file_path).name.replace(to_remove, "")
    output_path = os.path.join(STORAGE_DEC, output_name)

    with open(output_path, "wb") as f:
        f.write(plaintext)

    print("[+] Signature verified. File decrypted successfully.")


# ==========================================================
# FOLDER ENCRYPTION / DECRYPTION
# (Same pipeline as file encryption)
# ==========================================================

def encrypt_folder_for_user(user_label: str):
    """Encrypts and signs an entire folder for the selected user."""
    folder_path = pick_folder()
    if not folder_path:
        return

    user_id = USERS[user_label]
    password = getpass(f"[{user_label}] Enter password: ")
    key = derive_key(password, user_id)

    # Compress folder into ZIP bytes
    zip_bytes = zip_folder(folder_path)

    ciphertext = encrypt(zip_bytes, key)
    signature = sign_data(ciphertext, user_id)

    os.makedirs(STORAGE_ENC, exist_ok=True)

    folder_name = Path(folder_path).name
    tagged_name = f"{folder_name}__{user_id}.enc"
    output_path = os.path.join(STORAGE_ENC, tagged_name)

    with open(output_path, "wb") as f:
        f.write(struct.pack("I", len(signature)))
        f.write(signature)
        f.write(ciphertext)

    print(f"[+] Folder encrypted, signed, and saved as {tagged_name}")


def decrypt_folder_for_user(user_label: str):
    """Verifies signature and decrypts a folder backup."""
    file_path = choose_file(STORAGE_ENC)
    if not file_path:
        return

    user_id = USERS[user_label]
    password = getpass(f"[{user_label}] Enter password: ")
    key = derive_key(password, user_id)

    with open(file_path, "rb") as f:
        sig_len = struct.unpack("I", f.read(4))[0]
        signature = f.read(sig_len)
        ciphertext = f.read()

    if not verify_signature(ciphertext, signature, user_id):
        print("[-] Signature verification failed. Folder backup may be altered.")
        return

    zip_bytes = decrypt(ciphertext, key)

    restore_path = os.path.join(
        STORAGE_DEC,
        Path(file_path).stem + "_restored"
    )
    os.makedirs(restore_path, exist_ok=True)

    unzip_folder(zip_bytes, restore_path)

    print(f"[+] Folder decrypted and restored to {restore_path}")


# ==========================================================
# MAIN MENU
# ==========================================================

def main():
    """Main menu loop for the Secure Backup Tool."""
    while True:
        print("\nSECURE ENCRYPTED BACKUP TOOL")
        print("=" * 32)
        print("1. Generate RSA keys (first run)")
        print("2. Encrypt file (User A)")
        print("3. Encrypt file (User B)")
        print("4. Decrypt file (User A)")
        print("5. Decrypt file (User B)")
        print("6. Encrypt folder (User A)")
        print("7. Encrypt folder (User B)")
        print("8. Decrypt folder (User A)")
        print("9. Decrypt folder (User B)")
        print("10. Exit")

        choice = input("Choose option: ").strip()

        if choice == "1":
            generate_rsa_keys("UserA")
            generate_rsa_keys("UserB")
            print("[+] RSA key pairs generated for both users")

        elif choice == "2":
            encrypt_file("User A")
        elif choice == "3":
            encrypt_file("User B")
        elif choice == "4":
            decrypt_file("User A")
        elif choice == "5":
            decrypt_file("User B")
        elif choice == "6":
            encrypt_folder_for_user("User A")
        elif choice == "7":
            encrypt_folder_for_user("User B")
        elif choice == "8":
            decrypt_folder_for_user("User A")
        elif choice == "9":
            decrypt_folder_for_user("User B")
        elif choice == "10":
            print("Exiting...")
            break
        else:
            print("[-] Invalid option")


if __name__ == "__main__":
    main()