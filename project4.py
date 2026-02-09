import threading
import time
import tkinter as tk
from tkinter import messagebox

class BankAccount:
    def __init__(self, name, balance):
        self.name = name
        self.balance = balance
        self.lock = threading.Lock()

    def withdraw(self, amount):
        self.balance -= amount

    def deposit(self, amount):
        self.balance += amount

def transfer_deadlock(from_acc, to_acc, amount, label, transactions_done):
    try:
        amount = float(amount)
        if amount <= 0:
            messagebox.showerror("Error", "Amount must be greater than zero!")
            return
    except ValueError:
        messagebox.showerror("Error", "Invalid amount!")
        return

    label.config(text=f"Attempting transfer ${amount} from {from_acc.name} to {to_acc.name}...")

    # Lock first account
    from_acc.lock.acquire()
    label.config(text=f"{from_acc.name} locked! Waiting for {to_acc.name}...")

    time.sleep(2)  # Simulating delay (increasing deadlock chance)

    # Lock second account (Here deadlock will occur)
    to_acc.lock.acquire()
    label.config(text=f"{to_acc.name} locked! Performing transaction...")

    from_acc.withdraw(amount)
    to_acc.deposit(amount)

    # Unlocking accounts (This won't happen if deadlock occurs)
    to_acc.lock.release()
    from_acc.lock.release()

    label.config(text=f"Transfer of ${amount} completed!")
    update_balance_labels()
    
    transactions_done.append(True)
    if len(transactions_done) == total_transactions:
        messagebox.showinfo("Transaction Status", "Possible Deadlock Occurred!")

def update_balance_labels():
    for i, account in enumerate(bank_accounts):
        labels[i].config(text=f"{account.name} Balance: ${account.balance}")

# Create multiple bank accounts
bank_accounts = [
    BankAccount("Bank A", 5000),
    BankAccount("Bank B", 3000),
    BankAccount("Bank C", 4000),
    BankAccount("Bank D", 6000)
]

total_transactions = 4  # Number of transactions (Circular wait will cause deadlock)
transactions_done = []

# Create GUI window
root = tk.Tk()
root.title("Bank ATM Transaction Deadlock")
root.geometry("400x400")

labels = []
for account in bank_accounts:
    label = tk.Label(root, text=f"{account.name} Balance: ${account.balance}", font=("Arial", 12))
    label.pack(pady=5)
    labels.append(label)

label_status = tk.Label(root, text="", font=("Arial", 12), fg="red")
label_status.pack(pady=10)

# Deadlock scenario with multiple transactions
transactions = [
    (bank_accounts[0], bank_accounts[1]),  # Bank A → Bank B
    (bank_accounts[1], bank_accounts[2]),  # Bank B → Bank C
    (bank_accounts[2], bank_accounts[3]),  # Bank C → Bank D
    (bank_accounts[3], bank_accounts[0])   # Bank D → Bank A (cycle causing deadlock)
]

for i, (from_acc, to_acc) in enumerate(transactions):
    entry = tk.Entry(root, width=10)
    entry.pack(pady=5)
    btn = tk.Button(root, text=f"Transfer {from_acc.name} → {to_acc.name}",
                    command=lambda f=from_acc, t=to_acc, e=entry: threading.Thread(target=transfer_deadlock, args=(f, t, e.get(), label_status, transactions_done)).start())
    btn.pack(pady=5)

# Run the GUI
root.mainloop()
