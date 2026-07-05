<div align="center">

# 🔐 ZemAGrav

### 9Router Auto Add Account Bot

**Automated bulk Google account registration for [9Router](https://github.com/9router) Antigravity Provider**

Built with **Python** + **Playwright** | CLI Dashboard powered by **Rich**

[![Python](https://img.shields.io/badge/Python-3.9+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Playwright](https://img.shields.io/badge/Playwright-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev)
[![License](https://img.shields.io/badge/License-MIT-blueviolet?style=for-the-badge)](LICENSE)

---

![Dashboard Preview](https://via.placeholder.com/800x400/1a1a2e/00d4ff?text=ZemAGrav+CLI+Dashboard)

</div>

## 📖 Overview

ZemAGrav is a CLI automation tool that streamlines the process of adding multiple Google accounts to the **Antigravity Provider** within the **9Router** platform. Instead of manually adding each account one by one, simply prepare a list and let the bot handle the entire flow — from login to OAuth.

### ✨ Key Features

- 🚀 **Bulk Account Processing** — Add hundreds of Google accounts automatically
- 📊 **Live CLI Dashboard** — Real-time progress bar, statistics, and activity log using Rich
- 🔑 **Full OAuth Flow** — Handles Google login, password entry, and sign-in automatically
- 🧹 **Auto Cleanup** — Successfully added accounts are removed from `akun.txt`
- 🛡️ **Error Resilience** — Continues processing remaining accounts even if one fails
- 🖥️ **Non-Headless Mode** — Browser is visible for monitoring and troubleshooting

## 📋 Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.9+ |
| pip | Latest |
| 9Router | Running on `localhost:20128` |

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/Zeambut/ZemAGrav.git
cd ZemAGrav
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

### 3. Prepare Your Accounts

Create or edit `akun.txt` with your Google accounts:

```
email1@gmail.com:password1
email2@gmail.com:password2
email3@gmail.com:password3
```

> ⚠️ One account per line in `email:password` format.

### 4. Run the Bot

```bash
python bot.py
```

## 📂 Project Structure

```
ZeamAgrav/
├── bot.py              # Main bot script with CLI dashboard
├── akun.txt            # Google accounts list (email:password)
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## ⚙️ Configuration

You can customize the bot behavior by editing the constants in `bot.py`:

| Constant | Default | Description |
|----------|---------|-------------|
| `TARGET_URL` | `http://localhost:20128/` | 9Router local server URL |
| `AKUN_FILE` | `akun.txt` | Path to the accounts file |
| `ROUTER_PASSWORD` | `123456` | 9Router login password |
| `DELAY_BETWEEN_ACCOUNTS` | `0.5` | Delay (in seconds) between processing accounts |

## 📊 Dashboard

The bot features a beautiful real-time terminal dashboard that shows:

- **Progress Bar** — Visual progress with percentage
- **Statistics** — Email, status, success/failed counts, elapsed time
- **Activity Log** — Step-by-step log of the current and recent operations

## 🔄 How It Works

```
┌─────────────────────────────────────────────┐
│  1. Read accounts from akun.txt             │
│  2. For each account:                       │
│     a. Launch browser (Playwright)          │
│     b. Navigate to 9Router                  │
│     c. Login to 9Router dashboard           │
│     d. Navigate to Provider → Antigravity   │
│     e. Click "Add" and confirm              │
│     f. Handle Google OAuth login            │
│     g. Wait for sign-in to complete         │
│     h. Remove account from akun.txt         │
│  3. Display final summary                   │
└─────────────────────────────────────────────┘
```

## 🛠️ Built With

- **[Python](https://python.org)** — Core language
- **[Playwright](https://playwright.dev/python/)** — Browser automation
- **[Rich](https://rich.readthedocs.io/)** — Terminal dashboard & UI

## ⚠️ Disclaimer

This tool is intended for **educational purposes** and **personal use only**. Use responsibly and in accordance with Google's Terms of Service. The authors are not responsible for any misuse.

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

**Made with ❤️ by [Zeambut](https://github.com/Zeambut)**

⭐ Star this repo if you find it useful!

</div>
