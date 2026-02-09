import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# -------------------- Account Class ---------------------
class BankAccount:
    def __init__(self, name, balance, priority):
        self.name = name
        self.balance = balance
        self.priority = priority
        self.lock = threading.Lock()

    def withdraw(self, amount):
        self.balance -= amount

    def deposit(self, amount):
        self.balance += amount

# -------------------- Transfer Function ---------------------
def animate_transfer(label):
    icons = [transfer_icon1, transfer_icon2, transfer_icon3]
    for _ in range(3):
        for icon in icons:
            label.config(image=icon)
            root.update_idletasks()
            time.sleep(0.3)
    label.config(image=success_icon)

def transfer_priority(from_acc, to_acc, amount, label, transactions_done, bar, anim_label):
    try:
        amount = float(amount)
        if amount <= 0:
            messagebox.showerror("Error", "Amount must be greater than zero!")
            return
    except ValueError:
        messagebox.showerror("Error", "Invalid amount!")
        return

    label.config(text=f"Attempting ${amount} transfer from {from_acc.name} to {to_acc.name}...")
    bar.start(10)
    threading.Thread(target=animate_transfer, args=(anim_label,)).start()

    if from_acc.priority == to_acc.priority:
        time.sleep(2)
        label.config(text=f"Deadlock! Same priority: {from_acc.name} & {to_acc.name}", foreground='red')
        anim_label.config(image=error_icon)
        bar.stop()
        transactions_done.append(False)
        check_final_status(transactions_done)
        return

    first, second = (from_acc, to_acc) if from_acc.priority < to_acc.priority else (to_acc, from_acc)

    with first.lock:
        label.config(text=f"{first.name} locked. Waiting for {second.name}...")
        time.sleep(1)
        if not second.lock.acquire(timeout=2):
            label.config(text=f"Deadlock detected! {from_acc.name} → {to_acc.name} failed.", foreground='red')
            bar.stop()
            anim_label.config(image=error_icon)
            transactions_done.append(False)
            check_final_status(transactions_done)
            return
        try:
            from_acc.withdraw(amount)
            to_acc.deposit(amount)
        finally:
            second.lock.release()

    label.config(text=f"✅ ${amount} transferred {from_acc.name} → {to_acc.name}", foreground='green')
    bar.stop()
    anim_label.config(image=success_icon)
    update_balance_labels()
    transactions_done.append(True)
    check_final_status(transactions_done)

def check_final_status(transactions_done):
    if len(transactions_done) == 4:
        if all(transactions_done):
            messagebox.showinfo("Result", "✅ All transactions completed successfully! No Deadlocks.")
        else:
            messagebox.showerror("Deadlock Result", f"⚠️ {transactions_done.count(False)} transaction(s) failed due to deadlock!")

# -------------------- UI Functions ---------------------
def update_balance_labels():
    for i, acc in enumerate(bank_accounts):
        balance_labels[i].config(text=f"{acc.name} [Priority {acc.priority}] Balance: ${acc.balance}")

def build_transaction_ui(frame, account_pairs, transactions_done_list):
    global balance_labels
    balance_labels = []
    for acc in bank_accounts:
        l = ttk.Label(frame, text=f"{acc.name} [Priority {acc.priority}] Balance: ${acc.balance}", font=("Arial", 14))
        l.pack(pady=5)
        balance_labels.append(l)

    status_label = ttk.Label(frame, text="", font=("Arial", 13, "bold"))
    status_label.pack(pady=10)

    for from_acc, to_acc in account_pairs:
        trans_frame = ttk.Frame(frame)
        trans_frame.pack(pady=5)

        entry = ttk.Entry(trans_frame, width=10, font=("Arial", 12))
        entry.pack(side='left', padx=5)

        bar = ttk.Progressbar(trans_frame, orient='horizontal', length=120, mode='indeterminate')
        bar.pack(side='left', padx=5)

        anim = ttk.Label(trans_frame, image=default_icon)
        anim.pack(side='left', padx=5)

        btn = ttk.Button(trans_frame, text=f"Transfer {from_acc.name} → {to_acc.name}",
                         command=lambda f=from_acc, t=to_acc, e=entry, p=bar, a=anim:
                         threading.Thread(target=transfer_priority, args=(f, t, e.get(), status_label, transactions_done_list, p, a)).start())
        btn.pack(side='left', padx=5)

# -------------------- Setup ---------------------
root = tk.Tk()
root.title("Account Transaction Deadlock Demo")
root.geometry("950x800")
root.configure(bg="#e6f2ff")

# Load icons
transfer_icon1 = ImageTk.PhotoImage(Image.open("transfer1.png").resize((50, 50)))
transfer_icon2 = ImageTk.PhotoImage(Image.open("transfer2.png").resize((50, 50)))
transfer_icon3 = ImageTk.PhotoImage(Image.open("transfer3.png").resize((50, 50)))
success_icon = ImageTk.PhotoImage(Image.open("success.png").resize((50, 50)))
error_icon = ImageTk.PhotoImage(Image.open("error.png").resize((50, 50)))
default_icon = ImageTk.PhotoImage(Image.open("bank.png").resize((50, 50)))

# Title
ttk.Label(root, text="Account Transaction & Deadlock Simulator", font=("Arial", 20, "bold"), foreground="darkblue").pack(pady=10)

notebook = ttk.Notebook(root)
notebook.pack(expand=1, fill="both", padx=10, pady=10)

# -------------------- Deadlock Tab ---------------------
deadlock_tab = ttk.Frame(notebook)
notebook.add(deadlock_tab, text="⚠️ Deadlock Demo")

bank_accounts = [
    BankAccount("Account A", 5000, 1),
    BankAccount("Account B", 3000, 2),
    BankAccount("Account C", 4000, 2),
    BankAccount("Account D", 6000, 1)
]
transactions_deadlock = [
    (bank_accounts[0], bank_accounts[1]),
    (bank_accounts[1], bank_accounts[2]),
    (bank_accounts[2], bank_accounts[3]),
    (bank_accounts[3], bank_accounts[0])
]
transactions_done_deadlock = []
build_transaction_ui(deadlock_tab, transactions_deadlock, transactions_done_deadlock)

# -------------------- No Deadlock Tab ---------------------
no_deadlock_tab = ttk.Frame(notebook)
notebook.add(no_deadlock_tab, text="✅ No Deadlock Demo")

bank_accounts = [
    BankAccount("Account A", 5000, 1),
    BankAccount("Account B", 3000, 2),
    BankAccount("Account C", 4000, 3),
    BankAccount("Account D", 6000, 4)
]
transactions_nodl = [
    (bank_accounts[0], bank_accounts[1]),
    (bank_accounts[1], bank_accounts[2]),
    (bank_accounts[2], bank_accounts[3]),
    (bank_accounts[3], bank_accounts[0])
]
transactions_done_nodl = []
build_transaction_ui(no_deadlock_tab, transactions_nodl, transactions_done_nodl)

# -------------------- Priority Tab + Graph ---------------------
priority_tab = ttk.Frame(notebook)
notebook.add(priority_tab, text="📊 Priority Info")

# Display Priority
for acc in bank_accounts:
    ttk.Label(priority_tab, text=f"{acc.name} → Priority: {acc.priority}", font=("Arial", 14)).pack(pady=10)

# Efficiency Data (Static for demo; you can make this dynamic later)
efficiency_data = {
    "Account A": 85,
    "Account B": 90,
    "Account C": 78,
    "Account D": 95
}

# Efficiency Graph
eff_frame = ttk.LabelFrame(priority_tab, text="Efficiency Graph", padding=10)
eff_frame.pack(padx=10, pady=10, fill='both', expand=True)

fig = plt.Figure(figsize=(5, 3), dpi=100)
ax = fig.add_subplot(111)
names = list(efficiency_data.keys())
values = list(efficiency_data.values())
ax.bar(names, values, color='skyblue')
ax.set_title("Transaction Efficiency per Account")
ax.set_ylabel("Efficiency (%)")
ax.set_ylim(0, 100)

canvas = FigureCanvasTkAgg(fig, master=eff_frame)
canvas.draw()
canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

# -------------------- Run App ---------------------
root.mainloop()
