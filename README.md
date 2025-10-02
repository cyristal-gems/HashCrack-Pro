# HashCrack-Pro

**HashCrack-Pro** is a command-line tool for educational password hash cracking. It supports multiple attack modes — dictionary, rule-based, and brute-force — with features like salted hashes, PBKDF2 iterations, and parallel CPU processing.  

> ⚠️ Please use responsibly and only on hashes you have explicit permission to test.

## 🚀 Usage

Once installed, you can run the tool directly from the command line.

```bash
python HashCrack-Pro.py --hash-file targets.txt --dict wordlist.txt
```

### Examples

**1. Crack a simple MD5 hash with a wordlist**
```bash
python HashCrack-Pro.py --hash 5d41402abc4b2a76b9719d911017c592   --algorithm md5 --dict wordlist.txt
```

**2. Crack using a file of hashes**
```bash
python HashCrack-Pro.py --hash-file targets.txt --dict wordlist.txt
```

**3. Brute-force lowercase passwords (1–5 chars)**
```bash
python HashCrack-Pro.py --hash 5d41402abc4b2a76b9719d911017c592   --algorithm md5 --bruteforce --charset lower --min-len 1 --max-len 5
```

> ⚠️ **Important:** Use this tool only on hashes you own or have explicit permission to test. It is intended for learning and ethical security research.

## 📌 Installation & Dependencies
**HashCrack-Pro** is built using only the Python standard library — **no external packages are required**.  
If you later want to extend the tool (e.g., add support for bcrypt or Argon2), you can add those libraries to the `requirements.txt` file and install them with:

```bash
pip install -r requirements.txt
```

## ✨ Features
- Can try to crack different kinds of hashes (MD5, SHA1, SHA256, SHA512, PBKDF2-SHA256).
- Works with normal wordlists, simple rules that change the words a bit, or tries every possible password with brute force.
- Can use salts and repeat hashing (iterations) if the hash needs it.
- Uses your computer’s cores to go faster when testing passwords.
- Shows the result in the terminal in a clear way.
- Handles big wordlists without running out of memory.
 

## ⚙️ Tech Stack
- **Python 3** — Core language used to build the CLI and implement hashing, multiprocessing, and argument parsing.  
- **hashlib** — Provides implementations for MD5, SHA1, SHA256, SHA512 and PBKDF2-HMAC.  
- **argparse** — Powers the CLI interface and clean argument parsing.  
- **concurrent.futures** — Handles multiprocessing to speed up password cracking.  
- **itertools & string** — Generates brute-force candidates efficiently.  

## 🖥️ Contact
- **GitHub:** [github.com/cyristal-gems](https://github.com/cyristal-gems)  
- **LinkedIn:** [linkedin.com/in/cyristalj](https://linkedin.com/in/cyristalj)  
