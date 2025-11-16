# HDFC Bank ATM - Python Project (Full GUI Version)

## Description
This is a demo ATM application branded as **HDFC Bank**. It's a learning project: **not** a real bank system.
It includes a Tkinter GUI, SQLite database, transaction logging, and basic ATM operations.

## Files
- `main_gui.py` : GUI application (Tkinter)
- `db.py`       : Database helper (SQLite)
- `init_db.py`  : Initialize database with sample users (if you want)
- `assets/hdfc_logo.png` : Simple HDFC-style logo
- `atm.db`      : SQLite database (created/seeded)
- `README.md`

## How to run
1. Make sure Python 3.8+ is installed.
2. Install Pillow (for logo handling):
   ```bash
   pip install pillow
   ```
3. Run the app:
   ```bash
   python main_gui.py
   ```

## Sample accounts (already in DB)
- Account: `1001`, PIN: `1234`
- Account: `1002`, PIN: `4567`
- Account: `1003`, PIN: `7890`
- Account: `0987654321`, PIN: `8989`  (Your account)

## Notes
- This project is for learning only. Do NOT use in production.
- PINs are stored in plaintext in the demo DB. For real systems use hashed PINs.
