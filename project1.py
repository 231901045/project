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

def transfer(from_acc, to_acc, amount, label):
    try:
        amount = float(amount)
        if amount <= 0:
            messagebox.showerror("Error", "Amount must be greater than zero!")
            return
    except ValueError:
        messagebox.showerror("Error", "Invalid amount!")
        return

    label.config(text=f"Transferring ${amount} from {from_acc.name} to {to_acc.name}...")

    # Lock the first account
    from_acc.lock.acquire()
    time.sleep(1)  # Simulating delay

    # Lock the second account (Deadlock can happen here)
    to_acc.lock.acquire()

    from_acc.withdraw(amount)
    to_acc.deposit(amount)

    # Unlock accounts
    to_acc.lock.release()
    from_acc.lock.release()

    label.config(text=f"Transfer of ${amount} completed!")
    update_balance_labels()

def update_balance_labels():
    label_x.config(text=f"Bank X Balance: ${bank_x.balance}")
    label_y.config(text=f"Bank Y Balance: ${bank_y.balance}")

# Create bank accounts
bank_x = BankAccount("Bank X", 5000)
bank_y = BankAccount("Bank Y", 3000)

# Create GUI window
root = tk.Tk()
root.title("Bank ATM Transaction Deadlock")
root.geometry("400x300")

label_x = tk.Label(root, text=f"Bank X Balance: ${bank_x.balance}", font=("Arial", 12))
label_x.pack(pady=10)

label_y = tk.Label(root, text=f"Bank Y Balance: ${bank_y.balance}", font=("Arial", 12))
label_y.pack(pady=10)

entry_amount_x_to_y = tk.Entry(root, width=10)
entry_amount_x_to_y.pack(pady=5)
btn_transfer_x_to_y = tk.Button(root, text="Transfer X → Y", 
                                command=lambda: threading.Thread(target=transfer, args=(bank_x, bank_y, entry_amount_x_to_y.get(), label_status)).start())
btn_transfer_x_to_y.pack(pady=5)

entry_amount_y_to_x = tk.Entry(root, width=10)
entry_amount_y_to_x.pack(pady=5)
btn_transfer_y_to_x = tk.Button(root, text="Transfer Y → X", 
                                command=lambda: threading.Thread(target=transfer, args=(bank_y, bank_x, entry_amount_y_to_x.get(), label_status)).start())
btn_transfer_y_to_x.pack(pady=5)

label_status = tk.Label(root, text="", font=("Arial", 12), fg="blue")
label_status.pack(pady=10)

# Run the GUI
root.mainloop()
