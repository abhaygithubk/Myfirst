import sqlite3
from datetime import datetime

class BankDB:
    """HDFC-branded simple DB helper for the ATM project."""
    def __init__(self, dbfile='atm.db'):
        self.dbfile = dbfile
        self.conn = sqlite3.connect(self.dbfile)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self):
        cur = self.conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS users (
                account TEXT PRIMARY KEY,
                name TEXT,
                pin TEXT,
                balance REAL,
                is_locked INTEGER DEFAULT 0
            )
        ''')
        cur.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                account TEXT,
                type TEXT,
                date TEXT,
                amount REAL,
                balance_after REAL
            )
        ''')
        self.conn.commit()

    def add_user(self, account, name, pin, balance=0.0):
        cur = self.conn.cursor()
        cur.execute('INSERT OR REPLACE INTO users(account,name,pin,balance) VALUES (?,?,?,?)',
                    (account,name,pin,balance))
        self.conn.commit()

    def get_user(self, account):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM users WHERE account=?', (account,))
        return cur.fetchone()

    def check_pin(self, account, pin):
        user = self.get_user(account)
        if not user:
            return False
        return user['pin'] == pin

    def get_balance(self, account):
        user = self.get_user(account)
        return user['balance'] if user else 0.0

    def _record_tx(self, account, tx_type, amount, balance_after):
        cur = self.conn.cursor()
        cur.execute('INSERT INTO transactions(account,type,date,amount,balance_after) VALUES (?,?,?,?,?)',
                    (account,tx_type, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), amount, balance_after))
        self.conn.commit()

    def deposit(self, account, amount):
        cur = self.conn.cursor()
        bal = self.get_balance(account) + amount
        cur.execute('UPDATE users SET balance=? WHERE account=?', (bal,account))
        self.conn.commit()
        self._record_tx(account, 'DEPOSIT', amount, bal)

    def withdraw(self, account, amount):
        bal = self.get_balance(account)
        if amount <= 0:
            return False, "Invalid amount."
        if amount > bal:
            return False, "Insufficient funds."
        bal_after = bal - amount
        cur = self.conn.cursor()
        cur.execute('UPDATE users SET balance=? WHERE account=?', (bal_after, account))
        self.conn.commit()
        self._record_tx(account, 'WITHDRAW', amount, bal_after)
        return True, "Withdraw successful."

    def transfer(self, from_acct, to_acct, amount):
        if from_acct == to_acct:
            return False, "Cannot transfer to same account."
        if amount <= 0:
            return False, "Invalid amount."
        to_user = self.get_user(to_acct)
        if not to_user:
            return False, "Destination account not found."
        success, msg = self.withdraw(from_acct, amount)
        if not success:
            return False, msg
        self.deposit(to_acct, amount)
        return True, "Transfer successful."

    def get_transactions(self, account, limit=10):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM transactions WHERE account=? ORDER BY id DESC LIMIT ?', (account, limit))
        return cur.fetchall()

    def change_pin(self, account, new_pin):
        cur = self.conn.cursor()
        cur.execute('UPDATE users SET pin=? WHERE account=?', (new_pin, account))
        self.conn.commit()

    def close(self):
        self.conn.close()
