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

def transfer(from_acc, to_acc, amount, label, transaction_done):
    try:
        amount = float(amount)
        if amount <= 0:
            messagebox.showerror("Error", "Amount must be greater than zero!")
            return
    except ValueError:
        messagebox.showerror("Error", "Invalid amount!")
        return

    label.config(text=f"Transferring ${amount} from {from_acc.name} to {to_acc.name}...")

    # Deadlock prevention: Try acquiring locks in a fixed order
    first_lock, second_lock = (from_acc.lock, to_acc.lock) if id(from_acc) < id(to_acc) else (to_acc.lock, from_acc.lock)

    acquired_first = first_lock.acquire(timeout=2)
    if not acquired_first:
        label.config(text="Transaction failed: Could not lock first account.")
        messagebox.showwarning("Deadlock Warning", "Possible Deadlock Occurred! Transaction failed.")
        return

    time.sleep(1)  # Simulating delay

    acquired_second = second_lock.acquire(timeout=2)
    if not acquired_second:
        first_lock.release()
        label.config(text="Transaction failed: Could not lock second account.")
        messagebox.showwarning("Deadlock Warning", "Possible Deadlock Occurred! Transaction failed.")
        return

    from_acc.withdraw(amount)
    to_acc.deposit(amount)

    second_lock.release()
    first_lock.release()

    label.config(text=f"Transfer of ${amount} completed!")
    update_balance_labels()

    transaction_done.append(True)
    if len(transaction_done) == total_transactions:
        messagebox.showinfo("Transaction Status", "No Deadlock! All transactions completed successfully.")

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

total_transactions = 4  # Number of transactions to complete
transaction_done = []  # Keeps track of completed transactions

# Create GUI window
root = tk.Tk()
root.title("Bank ATM Transaction Deadlock")
root.geometry("400x400")

labels = []
for account in bank_accounts:
    label = tk.Label(root, text=f"{account.name} Balance: ${account.balance}", font=("Arial", 12))
    label.pack(pady=5)
    labels.append(label)

label_status = tk.Label(root, text="", font=("Arial", 12), fg="blue")
label_status.pack(pady=10)

# Add transaction buttons for multiple accounts
transactions = [
    (bank_accounts[0], bank_accounts[1]),  # Bank A → Bank B
    (bank_accounts[1], bank_accounts[2]),  # Bank B → Bank C
    (bank_accounts[2], bank_accounts[3]),  # Bank C → Bank D
    (bank_accounts[3], bank_accounts[0])   # Bank D → Bank A (cycle)
]

for i, (from_acc, to_acc) in enumerate(transactions):
    entry = tk.Entry(root, width=10)
    entry.pack(pady=5)
    btn = tk.Button(root, text=f"Transfer {from_acc.name} → {to_acc.name}",
                    command=lambda f=from_acc, t=to_acc, e=entry: threading.Thread(target=transfer, args=(f, t, e.get(), label_status, transaction_done)).start())
    btn.pack(pady=5)

# Run the GUI
root.mainloop()
