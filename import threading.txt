import threading
import time

class BankAccount:
    def __init__(self, balance):
        self.balance = balance
        self.lock = threading.Lock()

    def withdraw(self, amount):
        self.balance -= amount

    def deposit(self, amount):
        self.balance += amount

def transfer(from_acc, to_acc, amount):
    print(f"Attempting to transfer ${amount} from {from_acc} to {to_acc}")

    # Lock the first account
    from_acc.lock.acquire()
    print(f"Locked {from_acc}")

    time.sleep(1)  # Simulating processing time

    # Lock the second account (Deadlock can occur here)
    to_acc.lock.acquire()
    print(f"Locked {to_acc}")

    from_acc.withdraw(amount)
    to_acc.deposit(amount)
    
    print(f"Transfer of ${amount} successful!")

    # Unlock both accounts
    to_acc.lock.release()
    from_acc.lock.release()

# Creating two bank accounts
bank_x = BankAccount(5000)
bank_y = BankAccount(3000)

# Simulating two transfers happening at the same time
t1 = threading.Thread(target=transfer, args=(bank_x, bank_y, 1000))
t2 = threading.Thread(target=transfer, args=(bank_y, bank_x, 500))

t1.start()
t2.start()

t1.join()
t2.join()

print(f"Final Balance: Bank X = ${bank_x.balance}, Bank Y = ${bank_y.balance}")
