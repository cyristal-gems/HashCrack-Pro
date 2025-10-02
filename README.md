# HashCrack-Pro

## 📖 Summary
**HashCrack-Pro** is a command-line tool for educational password hash cracking.  
It supports multiple attack modes — dictionary, rule-based, and brute-force — with features like salted hashes, PBKDF2 iterations, and parallel CPU processing.  

> ⚠️ Please use responsibly and only on hashes you have explicit permission to test.

## 📌 Installation & Dependencies
**HashCrack-Pro** is built using only the Python standard library — **no external packages are required**.  
If you later want to extend the tool (e.g., add support for bcrypt or Argon2), you can add those libraries to the `requirements.txt` file and install them with:

```bash
pip install -r requirements.txt
```

## ✨ Features
- **Hashing algorithms**: MD5, SHA1, SHA256, SHA512, PBKDF2-SHA256  
- **Salt & iterations**: Supports per-hash salt and configurable PBKDF2 iterations  
- **Modes**: Dictionary, hybrid (rules + dictionary), brute-force  
- **Rule engine**: Case toggles, leetspeak, common suffixes, numeric suffixes  
- **Parallel processing**: Utilizes multiple CPU cores for faster cracking  
- **JSON or pretty text output** for easy integration or readable results  
- **Safe streaming of candidates** (no memory blowup with large wordlists)  

## ⚙️ Tech Stack
- **Python 3** — Core language used to build the CLI and implement hashing, multiprocessing, and argument parsing.  
- **hashlib** — Provides implementations for MD5, SHA1, SHA256, SHA512 and PBKDF2-HMAC.  
- **argparse** — Powers the CLI interface and clean argument parsing.  
- **concurrent.futures** — Handles multiprocessing to speed up password cracking.  
- **itertools & string** — Generates brute-force candidates efficiently.  

## 🖥️ Contact
- **GitHub:** [github.com/cyristal-gems](https://github.com/cyristal-gems)  
- **LinkedIn:** [linkedin.com/in/cyristalj](https://linkedin.com/in/cyristalj)  
