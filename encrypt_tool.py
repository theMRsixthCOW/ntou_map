import argparse
import base64
import getpass
import json
import os
import sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ITERATIONS = 100000
SALT_SIZE = 16
NONCE_SIZE = 12
DEFAULT_TARGET_FILES = ["data.json", "professors.json"]
PROJECT_ENCRYPTION_KEY = "ntou-map-vault-key-2026"

def derive_key(password: str, salt: bytes) -> bytes:
    """Derive a 256-bit AES key from passphrase using PBKDF2 HMAC-SHA256."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
    )
    return kdf.derive(password.encode("utf-8"))

def encrypt_data(data_bytes: bytes, password: str) -> dict:
    """Encrypt byte data using AES-256-GCM and return structured dictionary."""
    salt = os.urandom(SALT_SIZE)
    key = derive_key(password, salt)
    nonce = os.urandom(NONCE_SIZE)
    aesgcm = AESGCM(key)
    ciphertext = aesgcm.encrypt(nonce, data_bytes, None)
    
    return {
        "version": 1,
        "alg": "AES-256-GCM",
        "kdf": "PBKDF2-SHA256",
        "iterations": ITERATIONS,
        "salt": base64.b64encode(salt).decode("ascii"),
        "iv": base64.b64encode(nonce).decode("ascii"),
        "ciphertext": base64.b64encode(ciphertext).decode("ascii")
    }

def encrypt_file(file_path: str, password: str, output_path: str = None, delete_source: bool = True) -> str:
    """Encrypt a single file, save output as .enc, and optionally delete the source file."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Source file not found: {file_path}")
    
    resolved_src = os.path.abspath(file_path)
    if not output_path:
        output_path = file_path + ".enc"
    resolved_out = os.path.abspath(output_path)
    if resolved_src == resolved_out:
        raise ValueError("Source and output file paths must be different.")
        
    with open(file_path, "rb") as f:
        data_bytes = f.read()
        
    enc_dict = encrypt_data(data_bytes, password)
    
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(enc_dict, f, indent=2)
        
    print(f"✅ Encrypted '{file_path}' -> '{output_path}' ({os.path.getsize(output_path)} bytes)")

    if delete_source:
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            os.remove(file_path)
            print(f"🗑️ Deleted original unencrypted file '{file_path}' (safe from accidental GitHub commit).")
        else:
            print(f"⚠️ Warning: Encrypted file verification failed. Kept original '{file_path}'.")

    return output_path

def main():
    parser = argparse.ArgumentParser(description="Encrypt project files for secure GitHub uploading.")
    parser.add_argument("-f", "--file", help="Path to target file to encrypt (default: data.json and professors.json)")
    parser.add_argument("-o", "--output", help="Output file path (default: <file>.enc)")
    parser.add_argument("-p", "--password", help="Encryption password (default: built-in project vault key)")
    parser.add_argument("--keep-source", "--keep", action="store_true", help="Keep the original unencrypted file (default is to delete it after encryption)")
    
    args = parser.parse_args()
    
    password = args.password if args.password else PROJECT_ENCRYPTION_KEY
    delete_source = not args.keep_source

    if args.file:
        target_files = [args.file]
    else:
        # Default behavior: automatically target data.json and professors.json
        target_files = [f for f in DEFAULT_TARGET_FILES if os.path.exists(f)]
        if not target_files:
            print(f"ℹ️ No target files ({', '.join(DEFAULT_TARGET_FILES)}) found in the current directory.")
            print("   They may already be encrypted into .enc files. Run 'python decrypt_tool.py' to restore them.")
            return

    print(f"🔒 Encrypting target files using project vault key: {', '.join(target_files)}")
    
    for file_path in target_files:
        try:
            output_path = args.output if (args.file and args.output) else None
            encrypt_file(file_path, password, output_path=output_path, delete_source=delete_source)
        except Exception as e:
            print(f"❌ Encryption failed for '{file_path}': {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()
