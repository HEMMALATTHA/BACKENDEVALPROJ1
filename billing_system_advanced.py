# billing_system_advanced_fixed.py
import sqlite3
from tkinter import *
from tkinter import ttk, messagebox
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from datetime import datetime, date

GST_RATE = 0.18  # 18% GST

# ---------------- Database Setup ----------------
conn = sqlite3.connect("invoices.db")
cursor = conn.cursor()
cursor.execute("""
CREATE TABLE IF NOT EXISTS invoices(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    customer_name TEXT,
    items TEXT,
    subtotal REAL,
    gst REAL,
    total REAL
)
""")
conn.commit()

# ---------------- Functions ----------------
def calculate_total():
    try:
        qty = int(entry_qty.get())
        price = float(entry_price.get())
        subtotal = qty * price
        gst_amount = subtotal * GST_RATE
        total = subtotal + gst_amount
        label_subtotal_val.config(text=f"{subtotal:.2f}")
        label_gst_val.config(text=f"{gst_amount:.2f}")
        label_total_val.config(text=f"{total:.2f}")
        return subtotal, gst_amount, total
    except ValueError:
        messagebox.showerror("Input Error", "Enter valid quantity and price")
        return 0, 0, 0

def save_invoice():
    subtotal, gst_amount, total = calculate_total()
    if not entry_customer.get():
        messagebox.showerror("Input Error", "Enter customer name")
        return
    items = f"{entry_item.get()} x {entry_qty.get()} @ {entry_price.get()}"
    dt = datetime.now()
    date_str = dt.strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("INSERT INTO invoices(date, customer_name, items, subtotal, gst, total) VALUES(?,?,?,?,?,?)",
                   (date_str, entry_customer.get(), items, subtotal, gst_amount, total))
    conn.commit()
    messagebox.showinfo("Success", "Invoice saved successfully")
    generate_pdf(entry_customer.get(), items, subtotal, gst_amount, total, date_str)
    clear_fields()
    load_invoices()

def generate_pdf(customer, items, subtotal, gst_amount, total, date_str):
    filename = f"Invoice_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    c = canvas.Canvas(filename, pagesize=A4)
    c.setFillColor(colors.lightblue)
    c.rect(0, 750, 595, 50, fill=1)
    c.setFillColor(colors.black)
    c.setFont("Helvetica-Bold", 20)
    c.drawString(220, 760, "INVOICE")
    c.setFont("Helvetica", 12)
    c.drawString(50, 720, f"Date: {date_str}")
    c.drawString(50, 700, f"Customer: {customer}")
    c.drawString(50, 680, f"Items: {items}")
    c.drawString(50, 660, f"Subtotal: {subtotal:.2f}")
    c.drawString(50, 640, f"GST ({GST_RATE*100:.0f}%): {gst_amount:.2f}")
    c.drawString(50, 620, f"Total: {total:.2f}")
    c.save()
    messagebox.showinfo("PDF Generated", f"Invoice saved as {filename}")

def clear_fields():
    entry_customer.delete(0, END)
    entry_item.delete(0, END)
    entry_qty.delete(0, END)
    entry_price.delete(0, END)
    label_subtotal_val.config(text="0.00")
    label_gst_val.config(text="0.00")
    label_total_val.config(text="0.00")

def load_invoices(filter_date=None):
    for row in tree.get_children():
        tree.delete(row)
    query = "SELECT id, date, customer_name, total FROM invoices"
    params = ()
    if filter_date:
        query += " WHERE date(date)=?"
        params = (filter_date,)
    query += " ORDER BY id DESC"
    cursor.execute(query, params)
    for row in cursor.fetchall():
        tree.insert("", END, values=row)

def filter_today():
    today = date.today().strftime("%Y-%m-%d")
    load_invoices(today)

def filter_month():
    month_start = date.today().replace(day=1).strftime("%Y-%m-%d")
    cursor.execute("SELECT id, date, customer_name, total FROM invoices WHERE date(date) >= ? ORDER BY id DESC", (month_start,))
    for row in tree.get_children():
        tree.delete(row)
    for row in cursor.fetchall():
        tree.insert("", END, values=row)

# ---------------- Tkinter GUI ----------------
root = Tk()
root.title("Billing & Invoice System")
root.geometry("900x600")
root.configure(bg="#f0f8ff")

# --- Input Frame --- (Expanded)
frame_inputs = Frame(root, bg="#e6f2ff", bd=2, relief=RIDGE)
frame_inputs.place(x=20, y=20, width=400, height=450)  # increased height

Label(frame_inputs, text="Customer Name", bg="#e6f2ff").place(x=10, y=10)
entry_customer = Entry(frame_inputs, width=25)
entry_customer.place(x=140, y=10)

Label(frame_inputs, text="Item", bg="#e6f2ff").place(x=10, y=50)
entry_item = Entry(frame_inputs, width=25)
entry_item.place(x=140, y=50)

Label(frame_inputs, text="Quantity", bg="#e6f2ff").place(x=10, y=90)
entry_qty = Entry(frame_inputs, width=10)
entry_qty.place(x=140, y=90)

Label(frame_inputs, text="Price", bg="#e6f2ff").place(x=10, y=130)
entry_price = Entry(frame_inputs, width=10)
entry_price.place(x=140, y=130)

# Buttons
Button(frame_inputs, text="Calculate", bg="#4CAF50", fg="white", command=calculate_total).place(x=140, y=170)
Button(frame_inputs, text="Save Invoice", bg="#2196F3", fg="white", command=save_invoice).place(x=250, y=170)
Button(frame_inputs, text="Clear", bg="#f44336", fg="white", command=clear_fields).place(x=140, y=210)

# Totals
Label(frame_inputs, text="Subtotal:", bg="#e6f2ff").place(x=10, y=250)
label_subtotal_val = Label(frame_inputs, text="0.00", bg="#e6f2ff")
label_subtotal_val.place(x=140, y=250)

Label(frame_inputs, text="GST:", bg="#e6f2ff").place(x=10, y=280)
label_gst_val = Label(frame_inputs, text="0.00", bg="#e6f2ff")
label_gst_val.place(x=140, y=280)

Label(frame_inputs, text="Total:", bg="#e6f2ff").place(x=10, y=310)
label_total_val = Label(frame_inputs, text="0.00", bg="#e6f2ff")
label_total_val.place(x=140, y=310)

# --- Invoice List ---
frame_list = Frame(root, bg="#f0f8ff")
frame_list.place(x=440, y=20, width=430, height=550)

Label(frame_list, text="Saved Invoices", bg="#f0f8ff", font=("Arial", 14)).pack(pady=5)
columns = ("ID", "Date", "Customer", "Total")
tree = ttk.Treeview(frame_list, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=100)
tree.pack(fill=BOTH, expand=True, padx=5, pady=5)

# --- Report Buttons ---
frame_report = Frame(root, bg="#f0f8ff")
frame_report.place(x=20, y=480, width=400, height=90)
Button(frame_report, text="Today's Sales", bg="#4CAF50", fg="white", command=filter_today).place(x=20, y=20)
Button(frame_report, text="This Month's Sales", bg="#2196F3", fg="white", command=filter_month).place(x=150, y=20)
Button(frame_report, text="All Sales", bg="#FF9800", fg="white", command=load_invoices).place(x=310, y=20)

load_invoices()
root.mainloop()
