import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk
from PIL import Image, ImageTk

class BankAccount:
    def __init__(self, name, balance):
        self.name = name
        self.balance = balance
        self.lock = threading.Lock()

    def withdraw(self, amount):
        self.balance -= amount

    def deposit(self, amount):
        self.balance += amount

# Function for smooth animation
def animate_transfer(animation_label):
    icons = [transfer_icon1, transfer_icon2, transfer_icon3]
    for _ in range(3):
        for icon in icons:
            animation_label.config(image=icon)
            root.update_idletasks()
            time.sleep(0.3)
    animation_label.config(image=success_icon)

def transfer(from_acc, to_acc, amount, label, transaction_done, progress_bar, animation_label):
    try:
        amount = float(amount)
        if amount <= 0:
            messagebox.showerror("Error", "Amount must be greater than zero!")
            return
    except ValueError:
        messagebox.showerror("Error", "Invalid amount!")
        return

    label.config(text=f"Transferring ${amount} from {from_acc.name} to {to_acc.name}...", foreground='blue')
    progress_bar.start(10)
    threading.Thread(target=animate_transfer, args=(animation_label,)).start()

    first_lock, second_lock = (from_acc.lock, to_acc.lock) if id(from_acc) < id(to_acc) else (to_acc.lock, from_acc.lock)
    
    acquired_first = first_lock.acquire(timeout=2)
    if not acquired_first:
        label.config(text="Transaction failed: Could not lock first account.", foreground='red')
        progress_bar.stop()
        animation_label.config(image=error_icon)
        return
    
    time.sleep(1)
    
    acquired_second = second_lock.acquire(timeout=2)
    if not acquired_second:
        first_lock.release()
        label.config(text="Transaction failed: Could not lock second account.", foreground='red')
        progress_bar.stop()
        animation_label.config(image=error_icon)
        return

    from_acc.withdraw(amount)
    to_acc.deposit(amount)
    
    time.sleep(1)

    second_lock.release()
    first_lock.release()

    label.config(text=f"Transfer of ${amount} completed successfully!", foreground='green')
    progress_bar.stop()
    animation_label.config(image=success_icon)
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

total_transactions = 4
transaction_done = []

# Create GUI window
root = tk.Tk()
root.title("Bank ATM Transaction Deadlock")
root.geometry("800x650")
root.configure(bg="#e6f2ff")

frame = ttk.Frame(root, padding=20)
frame.pack(pady=10)

# Load icons
transfer_icon1 = ImageTk.PhotoImage(Image.open("transfer1.png").resize((50, 50)))
transfer_icon2 = ImageTk.PhotoImage(Image.open("transfer2.png").resize((50, 50)))
transfer_icon3 = ImageTk.PhotoImage(Image.open("transfer3.png").resize((50, 50)))
success_icon = ImageTk.PhotoImage(Image.open("success.png").resize((50, 50)))
default_icon = ImageTk.PhotoImage(Image.open("bank.png").resize((50, 50)))
error_icon = ImageTk.PhotoImage(Image.open("error.png").resize((50, 50)))

# Display Bank Icon
icon_label = ttk.Label(frame, image=default_icon)
icon_label.pack()

title_label = ttk.Label(frame, text="Bank ATM Transaction Simulator", font=("Arial", 18, "bold"), foreground="darkblue")
title_label.pack(pady=10)

labels = []
for account in bank_accounts:
    label = ttk.Label(frame, text=f"{account.name} Balance: ${account.balance}", font=("Arial", 14, "bold"), foreground="black")
    label.pack(pady=5)
    labels.append(label)

label_status = ttk.Label(frame, text="", font=("Arial", 14, "bold"))
label_status.pack(pady=10)

transactions = [
    (bank_accounts[0], bank_accounts[1]),
    (bank_accounts[1], bank_accounts[2]),
    (bank_accounts[2], bank_accounts[3]),
    (bank_accounts[3], bank_accounts[0])
]

for i, (from_acc, to_acc) in enumerate(transactions):
    trans_frame = ttk.Frame(frame)
    trans_frame.pack(pady=5, fill='x')
    
    entry = ttk.Entry(trans_frame, width=10, font=("Arial", 12))
    entry.pack(side='left', padx=10)
    
    progress_bar = ttk.Progressbar(trans_frame, orient='horizontal', length=120, mode='indeterminate')
    progress_bar.pack(side='left', padx=10)
    
    animation_label = ttk.Label(trans_frame, image=default_icon)
    animation_label.pack(side='left', padx=10)
    
    btn = ttk.Button(trans_frame, text=f"Transfer {from_acc.name} → {to_acc.name}",
                     command=lambda f=from_acc, t=to_acc, e=entry, p=progress_bar, a=animation_label: threading.Thread(target=transfer, args=(f, t, e.get(), label_status, transaction_done, p, a)).start())
    btn.pack(side='left', padx=10)

# Run the GUI
root.mainloop()
