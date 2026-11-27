import argparse
import base64
import getpass
import json
import os
import sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

DEFAULT_TARGET_FILES = ["data.json.enc", "professors.json.enc"]
PROJECT_ENCRYPTION_KEY = "ntou-map-vault-key-2026"

def derive_key(password: str, salt: bytes, iterations: int) -> bytes:
    """Derive a 256-bit AES key from passphrase using PBKDF2 HMAC-SHA256."""
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=iterations,
    )
    return kdf.derive(password.encode("utf-8"))

def decrypt_data(enc_dict: dict, password: str) -> bytes:
    """Decrypt structured dictionary payload into raw unencrypted bytes."""
    salt = base64.b64decode(enc_dict["salt"])
    nonce = base64.b64decode(enc_dict["iv"])
    ciphertext = base64.b64decode(enc_dict["ciphertext"])
    iterations = enc_dict.get("iterations", 100000)
    
    key = derive_key(password, salt, iterations)
    aesgcm = AESGCM(key)
    
    try:
        decrypted_bytes = aesgcm.decrypt(nonce, ciphertext, None)
        return decrypted_bytes
    except Exception as e:
        raise ValueError("Decryption failed. Incorrect passphrase or corrupted file!") from e

def decrypt_file(file_path: str, password: str, output_path: str = None, delete_enc: bool = False) -> str:
    """Decrypt a single .enc file and restore original contents."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Encrypted file not found: {file_path}")
        
    if not output_path:
        if file_path.endswith(".enc"):
            output_path = file_path[:-4]
        else:
            output_path = file_path + ".decrypted"
            
    with open(file_path, "r", encoding="utf-8") as f:
        enc_dict = json.load(f)
        
    decrypted_bytes = decrypt_data(enc_dict, password)
    
    with open(output_path, "wb") as f:
        f.write(decrypted_bytes)
        
    print(f"🔓 Decrypted '{file_path}' -> '{output_path}' ({os.path.getsize(output_path)} bytes)")
    print(f"✨ Restored original file '{output_path}' successfully.")

    if delete_enc:
        os.remove(file_path)
        print(f"🗑️ Deleted encrypted file '{file_path}'.")

    return output_path

def main():
    parser = argparse.ArgumentParser(description="Decrypt encrypted project files back to original state.")
    parser.add_argument("-f", "--file", help="Path to encrypted file (default: data.json.enc and professors.json.enc)")
    parser.add_argument("-o", "--output", help="Output restored file path")
    parser.add_argument("-p", "--password", help="Decryption password (default: built-in project vault key)")
    parser.add_argument("--delete-enc", action="store_true", help="Delete the .enc file after successfully restoring the original file")
    
    args = parser.parse_args()
    
    password = args.password if args.password else PROJECT_ENCRYPTION_KEY

    if args.file:
        target_files = [args.file]
    else:
        # Default behavior: automatically target data.json.enc and professors.json.enc
        target_files = [f for f in DEFAULT_TARGET_FILES if os.path.exists(f)]
        if not target_files:
            print(f"ℹ️ No encrypted target files ({', '.join(DEFAULT_TARGET_FILES)}) found in the current directory.")
            return

    print(f"🔓 Decrypting target files using project vault key: {', '.join(target_files)}")
    
    for file_path in target_files:
        try:
            output_path = args.output if (args.file and args.output) else None
            decrypt_file(file_path, password, output_path=output_path, delete_enc=args.delete_enc)
        except Exception as e:
            print(f"❌ Decryption failed for '{file_path}': {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()
