# HTML Tool v1.0.0
### HTML Encode / Decode (Written in Python)

A lightweight and powerful CLI utility written in Python for encoding and decoding HTML entities directly from the terminal. Perfect for processing web content, escaping user input, or decoding encoded HTML data.

---

## 📌 Features

- Encode special HTML characters (`&`, `<`, `>`, `"`, `'`)
- Full encoding mode (encode ALL characters to numeric entities)
- Decode HTML entities back to normal text
- Multiple iteration support (encode/decode multiple times)
- Smart decode mode (auto-detect and decode until no changes)
- Read from stdin (pipe support)
- Direct input from command argument
- Verbose mode for debugging
- Clean exit codes and error handling

---

## Options :

| Option          | Description                                    |
| --------------- | ---------------------------------------------- |
| `-e, --encode`  | Encode input (special characters only)         |
| `-eu, -e --unicode` | Encode in `unicode`                         |
| `-d, --decode`  | Decode HTML entities (default mode)            |
| `-s, --smart`   | Smart decode (repeatedly decode until no change) |
| `-t, --iterations N` | Number of encoding/decoding passes (default: 1) |
| `-full`         | Encode ALL characters to numeric entities      |
| `-v, --verbose` | Print progress information to stderr           |
| `text`          | Input string (optional if using stdin)         |

---

## 📦 Installation & Usage

### 1️⃣ Requirements

- Python 3.6 or higher
- No external dependencies (uses only standard library)

### Check Python version:

```bash
python3 --version
```
## Installation process:
```bash
git clone https://github.com/Shaikh-Khizer/html.git
cd html
```

---

## 📄 License

This project is licensed under the MIT License.  
See the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Shaikh Khizer**  
Computer Science Student | Penetration Tester
