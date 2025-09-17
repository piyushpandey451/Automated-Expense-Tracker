import sqlite3
from datetime import datetime
import pandas as pd
import schedule
import time
import threading
import tkinter as tk
from tkinter import ttk, messagebox


DB_NAME = "expenses.db"


# ------------------ Database Setup ------------------
def setup_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS expenses (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        category TEXT,
                        amount REAL,
                        date TEXT
                    )''')
    conn.commit()
    conn.close()


# ------------------ Add Expense ------------------
def add_expense(category, amount):
    if not category or not amount:
        messagebox.showwarning("Input Error", "Please enter category and amount")
        return

    try:
        amount = float(amount)
    except ValueError:
        messagebox.showerror("Invalid Input", "Amount must be a number")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO expenses (category, amount, date) VALUES (?, ?, ?)",
                   (category, amount, date))
    conn.commit()
    conn.close()

    messagebox.showinfo("Success", f"Added {category} - ₹{amount}")
    refresh_table()


# ------------------ View Expenses ------------------
def get_expenses():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses")
    rows = cursor.fetchall()
    conn.close()
    return rows


def refresh_table():
    for row in tree.get_children():
        tree.delete(row)

    for row in get_expenses():
        tree.insert("", "end", values=row)


# ------------------ Export Report ------------------
def export_report():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM expenses", conn)
    filename = "expense_report.csv"
    df.to_csv(filename, index=False)
    conn.close()
    messagebox.showinfo("Report Generated", f"Report saved as {filename}")


# ------------------ Automation ------------------
def automation_job():
    export_report()


def start_scheduler():
    schedule.every().day.at("21:00").do(automation_job)
    messagebox.showinfo("Scheduler", "Auto report scheduled daily at 9 PM")

    def run_schedule():
        while True:
            schedule.run_pending()
            time.sleep(1)

    threading.Thread(target=run_schedule, daemon=True).start()


# ------------------ Tkinter GUI ------------------
def run_gui():
    global root, tree, category_entry, amount_entry

    root = tk.Tk()
    root.title("💰 Expense Tracker")
    root.geometry("700x500")
    root.configure(bg="#f4f6f7")  # soft background

    # --- Title Banner ---
    title = tk.Label(root, text="Expense Tracker", 
                     font=("Helvetica", 20, "bold"),
                     bg="#2c3e50", fg="white", pady=10)
    title.pack(fill="x")

    # --- Input Frame ---
    frame = tk.Frame(root, bg="#f4f6f7")
    frame.pack(pady=15)

    tk.Label(frame, text="Category:", font=("Arial", 12), bg="#f4f6f7").grid(row=0, column=0, padx=5, pady=5, sticky="w")
    category_entry = tk.Entry(frame, font=("Arial", 12), width=15, relief="solid", bd=1)
    category_entry.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(frame, text="Amount:", font=("Arial", 12), bg="#f4f6f7").grid(row=0, column=2, padx=5, pady=5, sticky="w")
    amount_entry = tk.Entry(frame, font=("Arial", 12), width=15, relief="solid", bd=1)
    amount_entry.grid(row=0, column=3, padx=5, pady=5)

    add_btn = tk.Button(frame, text="➕ Add Expense", font=("Arial", 11, "bold"),
                        bg="#27ae60", fg="white", relief="flat",
                        activebackground="#2ecc71", activeforeground="white",
                        command=lambda: add_expense(category_entry.get(), amount_entry.get()))
    add_btn.grid(row=0, column=4, padx=10, pady=5)

    # --- Treeview Table ---
    style = ttk.Style()
    style.configure("mystyle.Treeview", 
                    font=("Arial", 11),
                    rowheight=25)
    style.configure("mystyle.Treeview.Heading", 
                    font=("Arial", 12, "bold"),
                    background="#34495e", foreground="white")
    style.map("mystyle.Treeview", 
              background=[("selected", "#2ecc71")], 
              foreground=[("selected", "white")])

    columns = ("ID", "Category", "Amount", "Date")
    tree = ttk.Treeview(root, columns=columns, show="headings", style="mystyle.Treeview", height=12)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=120)

    # Alternate row colors
    tree.tag_configure("oddrow", background="#ecf0f1")
    tree.tag_configure("evenrow", background="white")

    tree.pack(pady=10, fill="x", padx=20)

    refresh_table()

    # --- Buttons Frame ---
    btn_frame = tk.Frame(root, bg="#f4f6f7")
    btn_frame.pack(pady=15)

    export_btn = tk.Button(btn_frame, text="📂 Export Report", font=("Arial", 11, "bold"),
                           bg="#2980b9", fg="white", relief="flat",
                           activebackground="#3498db", activeforeground="white",
                           command=export_report)
    export_btn.grid(row=0, column=0, padx=15, pady=5)

    schedule_btn = tk.Button(btn_frame, text="⏰ Start Scheduler", font=("Arial", 11, "bold"),
                             bg="#e67e22", fg="white", relief="flat",
                             activebackground="#d35400", activeforeground="white",
                             command=start_scheduler)
    schedule_btn.grid(row=0, column=1, padx=15, pady=5)

    exit_btn = tk.Button(btn_frame, text="❌ Exit", font=("Arial", 11, "bold"),
                         bg="#c0392b", fg="white", relief="flat",
                         activebackground="#e74c3c", activeforeground="white",
                         command=root.quit)
    exit_btn.grid(row=0, column=2, padx=15, pady=5)

    root.mainloop()



if __name__ == "__main__":
    setup_database()
    run_gui()
