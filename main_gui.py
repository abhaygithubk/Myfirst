import tkinter as tk
from tkinter import simpledialog, messagebox, ttk
from db import BankDB
import os

DB_FILE = 'atm.db'
db = BankDB(DB_FILE)

class ATMApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('HDFC Bank ATM')
        self.geometry('520x420')
        self.resizable(False, False)
        self.configure(bg='white')
        self.current_account = None
        self._build_ui()

    def _build_ui(self):
        # Top header with logo
        top = tk.Frame(self, bg='white')
        top.pack(fill='x', pady=8)
        logo_path = os.path.join(os.path.dirname(__file__), 'assets', 'hdfc_logo.png')
        try:
            from PIL import Image, ImageTk
            img = Image.open(logo_path)
            img = img.resize((360,80))
            self.logo_img = ImageTk.PhotoImage(img)
            lbl = tk.Label(top, image=self.logo_img, bg='white')
            lbl.pack()
        except Exception:
            lbl = tk.Label(top, text='HDFC Bank ATM', font=('Arial',18,'bold'), bg='white', fg='#003870')
            lbl.pack()

        # Login frame
        self.login_frame = tk.Frame(self, bg='white', padx=20, pady=10)
        self.login_frame.pack(pady=6)
        tk.Label(self.login_frame, text='Account Number', bg='white').grid(row=0, column=0, sticky='e')
        self.account_entry = tk.Entry(self.login_frame, width=24)
        self.account_entry.grid(row=0, column=1, padx=8, pady=4)
        tk.Label(self.login_frame, text='PIN', bg='white').grid(row=1, column=0, sticky='e')
        self.pin_entry = tk.Entry(self.login_frame, show='*', width=24)
        self.pin_entry.grid(row=1, column=1, padx=8, pady=4)
        tk.Button(self.login_frame, text='Login', command=self.login, width=12).grid(row=2, column=0, columnspan=2, pady=8)

        # Main menu (hidden until login)
        self.menu_frame = tk.Frame(self, bg='white', padx=12, pady=10)
        # Buttons: Balance, Deposit, Withdraw, Transfer, Mini-Statement, Change PIN, Logout
        actions = [
            ('Balance', self.show_balance),
            ('Deposit', self.deposit),
            ('Withdraw', self.withdraw),
            ('Transfer', self.transfer),
            ('Mini Statement', self.mini_statement),
            ('Change PIN', self.change_pin),
            ('Logout', self.logout)
        ]
        for i,(t,cmd) in enumerate(actions):
            btn = tk.Button(self.menu_frame, text=t, width=18, command=cmd)
            btn.grid(row=i//2, column=i%2, padx=8, pady=6)

    def login(self):
        acct = self.account_entry.get().strip()
        pin = self.pin_entry.get().strip()
        user = db.get_user(acct)
        if not user:
            messagebox.showerror('Login Failed', 'Account not found.')
            return
        if not db.check_pin(acct, pin):
            messagebox.showerror('Login Failed', 'Incorrect PIN.')
            return
        self.current_account = acct
        self.login_frame.pack_forget()
        self.menu_frame.pack(pady=6)
        messagebox.showinfo('Welcome', f"Welcome, {user['name']}!\nLogged in to HDFC Bank ATM.")

    def show_balance(self):
        bal = db.get_balance(self.current_account)
        messagebox.showinfo('Balance', f'Your balance is ₹{bal:.2f}')

    def deposit(self):
        amt = simpledialog.askfloat('Deposit', 'Enter amount to deposit:', minvalue=1.0)
        if amt:
            db.deposit(self.current_account, amt)
            messagebox.showinfo('Success', f'Deposited ₹{amt:.2f}')

    def withdraw(self):
        amt = simpledialog.askfloat('Withdraw', 'Enter amount to withdraw:', minvalue=1.0)
        if amt:
            success, msg = db.withdraw(self.current_account, amt)
            if success:
                messagebox.showinfo('Success', msg)
            else:
                messagebox.showerror('Failed', msg)

    def transfer(self):
        to_acct = simpledialog.askstring('Transfer', 'Transfer to account #:')
        if not to_acct:
            return
        amt = simpledialog.askfloat('Transfer', 'Amount to transfer:', minvalue=1.0)
        if amt:
            success, msg = db.transfer(self.current_account, to_acct.strip(), amt)
            if success:
                messagebox.showinfo('Success', msg)
            else:
                messagebox.showerror('Failed', msg)

    def mini_statement(self):
        rows = db.get_transactions(self.current_account, limit=10)
        text = 'Date | Type | Amount | Balance After\n' + '-'*48 + '\n'
        for r in rows:
            text += f"{r['date']} | {r['type']} | ₹{r['amount']:.2f} | ₹{r['balance_after']:.2f}\n"
        # show in a scrolled window
        win = tk.Toplevel(self)
        win.title('Mini Statement - HDFC ATM')
        txt = tk.Text(win, width=64, height=16)
        txt.pack(padx=8, pady=8)
        txt.insert('1.0', text)
        txt.config(state='disabled')

    def change_pin(self):
        new_pin = simpledialog.askstring('Change PIN', 'Enter new 4-digit PIN:', show='*')
        if new_pin and len(new_pin.strip())>=4:
            db.change_pin(self.current_account, new_pin.strip())
            messagebox.showinfo('PIN Changed', 'PIN updated successfully.')

    def logout(self):
        self.current_account = None
        self.menu_frame.pack_forget()
        self.account_entry.delete(0, 'end')
        self.pin_entry.delete(0, 'end')
        self.login_frame.pack(pady=6)
        messagebox.showinfo('Logged out', 'You have been logged out.')

if __name__ == '__main__':
    app = ATMApp()
    app.mainloop()
