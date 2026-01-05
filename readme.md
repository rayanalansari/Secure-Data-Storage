SECURE BACKUP TOOL - README
===========================

This is a console-based Secure Backup Tool that allows two users to encrypt and decrypt
files and folders with strong cryptography, including AES-256-GCM encryption and
RSA digital signatures for integrity and authenticity.

---

REQUIREMENTS
------------
- Python 3.9 or higher
- pip (Python package manager)

No GUI is needed; all interaction happens in the console.

---

PROJECT STRUCTURE
-----------------
crypto/                  # Internal cryptographic modules
    symmetric.py          # AES encryption/decryption
    key_manager.py        # Key derivation and management
    asymmetric.py         # RSA key generation, signing, verification
    folder_encryptor.py   # Folder compression & extraction
storage/
    encrypted/            # Encrypted files/folders will be stored here
    decrypted/            # Decrypted files/folders will be stored here
main.py                  # Main script to run the backup tool
README.txt               # This instruction file

---

SETUP AND RUNNING INSTRUCTIONS
------------------------------

1. **Run the main program**
main.py

2. **Generate RSA keys for users**
Run option 1 to generate public & private keys for 2 users, user A and user B

