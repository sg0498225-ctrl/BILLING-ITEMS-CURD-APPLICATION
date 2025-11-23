import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
# Database setup and operations
class BillingDB:
    def __init__(self, db_name="billing.db"):
        self.conn = sqlite3.connect(db_name)
        self.create_table()

    def create_table(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS billing_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                price REAL NOT NULL
            )
        """)
        self.conn.commit()

    def add_item(self, name, quantity, price):
        cursor = self.conn.cursor()
        cursor.execute("INSERT INTO billing_items (name, quantity, price) VALUES (?, ?, ?)",
                       (name, quantity, price))
        self.conn.commit()

    def update_item(self, item_id, name, quantity, price):
        cursor = self.conn.cursor()
        cursor.execute("""
            UPDATE billing_items 
            SET name=?, quantity=?, price=? 
            WHERE id=?
        """, (name, quantity, price, item_id))
        self.conn.commit()

    def delete_item(self, item_id):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM billing_items WHERE id=?", (item_id,))
        self.conn.commit()

    def fetch_all(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM billing_items")
        return cursor.fetchall()

# UI Application
class BillingApp:
    def __init__(self, root):
        self.db = BillingDB()
        self.root = root
        self.root.title("Billing Item CRUD Application")

        self.selected_item_id = None

        # Form frame
        form_frame = tk.Frame(root)
        form_frame.pack(pady=10)

        # Name
        tk.Label(form_frame, text="Name:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.name_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.name_var).grid(row=0, column=1, padx=5, pady=5)

        # Quantity
        tk.Label(form_frame, text="Quantity:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.quantity_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.quantity_var).grid(row=1, column=1, padx=5, pady=5)

        # Price
        tk.Label(form_frame, text="Price:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.price_var = tk.StringVar()
        tk.Entry(form_frame, textvariable=self.price_var).grid(row=2, column=1, padx=5, pady=5)

        # Buttons
        button_frame = tk.Frame(root)
        button_frame.pack(pady=5)

        tk.Button(button_frame, text="Add", command=self.add_item).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Update", command=self.update_item).grid(row=0, column=1, padx=10)
        tk.Button(button_frame, text="Delete", command=self.delete_item).grid(row=0, column=2, padx=10)
        tk.Button(button_frame, text="Clear", command=self.clear_form).grid(row=0, column=3, padx=10)

        # Treeview for displaying billing items
        columns = ("ID", "Name", "Quantity", "Price", "Total")
        self.tree = ttk.Treeview(root, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
            if col == "Name":
                self.tree.column(col, width=150)
            else:
                self.tree.column(col, width=80, anchor="center")
        self.tree.pack(pady=10, fill="x")

        self.tree.bind("<<TreeviewSelect>>", self.on_item_select)

        self.load_items()

    def load_items(self):
        # Clear current content
        for item in self.tree.get_children():
            self.tree.delete(item)
        # Load from DB
        items = self.db.fetch_all()
        for item in items:
            item_id, name, quantity, price = item
            total = quantity * price
            self.tree.insert("", "end", values=(item_id, name, quantity, f"{price:.2f}", f"{total:.2f}"))

    def add_item(self):
        name = self.name_var.get().strip()
        quantity = self.quantity_var.get().strip()
        price = self.price_var.get().strip()

        if not name or not quantity or not price:
            messagebox.showerror("Error", "Please fill all fields.")
            return
        if not quantity.isdigit() or int(quantity) <= 0:
            messagebox.showerror("Error", "Quantity should be a positive integer.")
            return
        try:
            price_val = float(price)
            if price_val <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Price should be a positive number.")
            return

        self.db.add_item(name, int(quantity), price_val)
        self.load_items()
        self.clear_form()
        messagebox.showinfo("Success", "Billing item added successfully.")

    def update_item(self):
        if self.selected_item_id is None:
            messagebox.showerror("Error", "Please select an item to update.")
            return

        name = self.name_var.get().strip()
        quantity = self.quantity_var.get().strip()
        price = self.price_var.get().strip()

        if not name or not quantity or not price:
            messagebox.showerror("Error", "Please fill all fields.")
            return
        if not quantity.isdigit() or int(quantity) <= 0:
            messagebox.showerror("Error", "Quantity should be a positive integer.")
            return
        try:
            price_val = float(price)
            if price_val <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Price should be a positive number.")
            return

        self.db.update_item(self.selected_item_id, name, int(quantity), price_val)
        self.load_items()
        self.clear_form()
        messagebox.showinfo("Success", "Billing item updated successfully.")

    def delete_item(self):
        if self.selected_item_id is None:
            messagebox.showerror("Error", "Please select an item to delete.")
            return

        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this item?")
        if confirm:
            self.db.delete_item(self.selected_item_id)
            self.load_items()
            self.clear_form()
            messagebox.showinfo("Success", "Billing item deleted successfully.")

    def clear_form(self):
        self.name_var.set("")
        self.quantity_var.set("")
        self.price_var.set("")
        self.selected_item_id = None
        self.tree.selection_remove(self.tree.selection())

    def on_item_select(self, event):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            values = item['values']
            self.selected_item_id = values[0]
            self.name_var.set(values[1])
            self.quantity_var.set(values[2])
            self.price_var.set(values[3])
        else:
            self.clear_form()

if __name__ == "__main__":
    root = tk.Tk()
    app = BillingApp(root)
    root.geometry("550x400")
    root.mainloop()
