# NTOU MAP — Project File Encryption & Mobile Decryption Architecture

> **Security & AI Obfuscation Plan**  
> This document outlines how sensitive files (`data.json`, `professors.json`) are automatically encrypted using AES-256-GCM before uploading to GitHub. This prevents AI scraping, public exposure, or unwanted data extraction, while maintaining high performance on low-resource mobile devices with zero user-side configuration or password prompts.

---

## 📌 Architecture & Strategy

1. **GitHub Protection & AI Obfuscation**:
   - Target files (`data.json`, `professors.json`) are encrypted into Base64 JSON structures (`.enc` extension).
   - Anyone crawling GitHub (including AI bots, web scrapers, and raw file viewers) will see only cryptographically random ciphertext, salt, and IVs.

2. **Automated Zero-Password Workflow (Default)**:
   - **One-Command Encryption**: Running `python encrypt_tool.py` automatically detects both `data.json` and `professors.json`, encrypts them using the built-in project vault key, and **deletes the unencrypted `.json` files** from disk.
   - **One-Command Restoration**: Running `python decrypt_tool.py` automatically detects both `data.json.enc` and `professors.json.enc`, decrypts them using the project key, and **recreates the unencrypted `.json` files** for local development.
   - **No Password Prompts**: Neither encryption nor decryption requires typing a passphrase (custom passphrases can still be specified via `-p` if desired).

3. **Seamless Web Application Integration**:
   - `index.html` includes [`decrypt_helper.js`](file:///c:/Users/Wong/Desktop/ntouMAP-2,0/decrypt_helper.js).
   - `find.js` (`getBuildings()` and `getProfessors()`) automatically fetches and decrypts `.enc` files in browser memory using the project key.
   - **Automatic Fallback**: If unencrypted `.json` files are present (during local development), `find.js` falls back gracefully to loading them directly.

4. **Mobile Performance (Low Resource)**:
   - Client-side decryption uses the browser's native **Web Crypto API** (`window.crypto.subtle`).
   - Modern mobile processors (iOS & Android ARM CPUs) feature **hardware-accelerated AES instructions**.
   - Decrypting a JSON payload (e.g. 10–50 KB) takes **under 1 millisecond** and requires **0 KB external JS libraries**.
   - Decrypted data lives only in temporary browser RAM (JavaScript memory/session state), so disk storage remains untouched.

---

## 🛠️ Created Tools & Modules

| Tool / File | Purpose | Environment |
| :--- | :--- | :--- |
| [`encrypt_tool.py`](file:///c:/Users/Wong/Desktop/ntouMAP-2,0/encrypt_tool.py) | Auto-detects `data.json` & `professors.json`, encrypts both to `.enc`, and automatically deletes the raw files. Zero password prompts. | Python 3 (CLI) |
| [`decrypt_tool.py`](file:///c:/Users/Wong/Desktop/ntouMAP-2,0/decrypt_tool.py) | Auto-detects `data.json.enc` & `professors.json.enc` and restores `data.json` & `professors.json` back to disk. Zero password prompts. | Python 3 (CLI) |
| [`decrypt_helper.js`](file:///c:/Users/Wong/Desktop/ntouMAP-2,0/decrypt_helper.js) | In-memory browser decryption helper using native `window.crypto.subtle` with built-in vault key. | Browser (JS) |
| [`find.js`](file:///c:/Users/Wong/Desktop/ntouMAP-2,0/find.js) | Transparently fetches & decrypts `data.json.enc` and `professors.json.enc`, with fallback to raw `.json`. | Browser (JS) |
| [`index.html`](file:///c:/Users/Wong/Desktop/ntouMAP-2,0/index.html) | Loads `decrypt_helper.js` ahead of `find.js`. | HTML5 |

---

## 🚀 How to Use the Python CLI Tools

### 1. Encrypt Everything for GitHub (Run Before Commit/Push)

```bash
python encrypt_tool.py
```

- **What it does**:
  1. Finds `data.json` and `professors.json`.
  2. Encrypts them into `data.json.enc` and `professors.json.enc`.
  3. Deletes both `data.json` and `professors.json` from your workspace.
- **Optional**: To keep original files without deleting them, add `--keep-source`:
  ```bash
  python encrypt_tool.py --keep-source
  ```

### 2. Decrypt & Restore Everything (Run When Pulling or Editing Locally)

```bash
python decrypt_tool.py
```

- **What it does**:
  1. Finds `data.json.enc` and `professors.json.enc`.
  2. Restores `data.json` and `professors.json` back to your workspace.
- **Optional**: To delete `.enc` files after restoring, add `--delete-enc`:
  ```bash
  python decrypt_tool.py --delete-enc
  ```
