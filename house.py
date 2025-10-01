import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# File to store data
DATA_FILE = 'expenses.csv'

# Initialize CSV if it doesn't exist
if not os.path.exists(DATA_FILE):
    df = pd.DataFrame(columns=['date', 'type', 'category', 'amount', 'description'])
    df.to_csv(DATA_FILE, index=False)

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Personal Expense Tracker")
        self.root.geometry("600x400")
        
        # Create menu
        menubar = tk.Menu(root)
        root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Exit", command=root.quit)
        
        # Buttons frame
        button_frame = tk.Frame(root)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Add Transaction", command=self.add_transaction).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="View Summary", command=self.view_summary).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="View Chart", command=self.view_chart).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Edit/Delete Transaction", command=self.edit_delete).pack(side=tk.LEFT, padx=10)
        
        # Status label
        self.status = tk.Label(root, text="Ready", relief=tk.SUNKEN, anchor=tk.W)
        self.status.pack(side=tk.BOTTOM, fill=tk.X)
    
    def load_data(self):
        """Load data from CSV."""
        if not os.path.exists(DATA_FILE) or os.path.getsize(DATA_FILE) == 0:
            return pd.DataFrame()
        return pd.read_csv(DATA_FILE)
    
    def save_data(self, df):
        """Save data to CSV."""
        df.to_csv(DATA_FILE, index=False)
    
    def add_transaction(self):
        """GUI for adding a new transaction."""
        add_window = tk.Toplevel(self.root)
        add_window.title("Add Transaction")
        add_window.geometry("300x200")
        
        tk.Label(add_window, text="Type:").grid(row=0, column=0, sticky=tk.W, padx=10, pady=5)
        type_var = tk.StringVar(value="income")
        tk.Radiobutton(add_window, text="Income", variable=type_var, value="income").grid(row=0, column=1)
        tk.Radiobutton(add_window, text="Expense", variable=type_var, value="expense").grid(row=0, column=2)
        
        tk.Label(add_window, text="Category:").grid(row=1, column=0, sticky=tk.W, padx=10, pady=5)
        category_entry = tk.Entry(add_window)
        category_entry.grid(row=1, column=1, columnspan=2, sticky=tk.W+tk.E, padx=10, pady=5)
        
        tk.Label(add_window, text="Amount:").grid(row=2, column=0, sticky=tk.W, padx=10, pady=5)
        amount_entry = tk.Entry(add_window)
        amount_entry.grid(row=2, column=1, columnspan=2, sticky=tk.W+tk.E, padx=10, pady=5)
        
        tk.Label(add_window, text="Description:").grid(row=3, column=0, sticky=tk.W, padx=10, pady=5)
        desc_entry = tk.Entry(add_window)
        desc_entry.grid(row=3, column=1, columnspan=2, sticky=tk.W+tk.E, padx=10, pady=5)
        
        def submit():
            trans_type = type_var.get()
            category = category_entry.get().strip()
            try:
                amount = float(amount_entry.get())
            except ValueError:
                messagebox.showerror("Error", "Invalid amount!")
                return
            description = desc_entry.get().strip()
            
            if not category or not description:
                messagebox.showerror("Error", "Category and description required!")
                return
            
            date = datetime.now().strftime('%Y-%m-%d')
            signed_amount = amount if trans_type == 'income' else -amount
            
            df = self.load_data()
            new_row = pd.DataFrame({
                'date': [date],
                'type': [trans_type],
                'category': [category],
                'amount': [signed_amount],
                'description': [description]
            })
            df = pd.concat([df, new_row], ignore_index=True)
            self.save_data(df)
            self.status.config(text="Transaction added!")
            add_window.destroy()
        
        tk.Button(add_window, text="Submit", command=submit).grid(row=4, column=1, pady=10)
    
    def view_summary(self):
        """Display summary in a new window."""
        df = self.load_data()
        if df.empty:
            messagebox.showinfo("Info", "No data available!")
            return
        
        # Filter for current month (dynamic)
        current_month = datetime.now().strftime('%Y-%m')
        month_df = df[df['date'].str.startswith(current_month)]
        
        if month_df.empty:
            messagebox.showinfo("Info", f"No data for {current_month}!")
            return
        
        total_income = month_df[month_df['type'] == 'income']['amount'].sum()
        total_expense = abs(month_df[month_df['type'] == 'expense']['amount'].sum())
        balance = total_income - total_expense
        
        expense_by_cat = month_df[month_df['type'] == 'expense'][['category', 'amount']].groupby('category').sum()
        expense_by_cat['amount'] = abs(expense_by_cat['amount'])
        
        summary_window = tk.Toplevel(self.root)
        summary_window.title("Monthly Summary")
        summary_window.geometry("400x300")
        
        text = tk.Text(summary_window, wrap=tk.WORD)
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        summary_text = f"Summary for {current_month}\n\n"
        summary_text += f"Total Income: ${total_income:.2f}\n"
        summary_text += f"Total Expenses: ${total_expense:.2f}\n"
        summary_text += f"Balance: ${balance:.2f}\n\n"
        summary_text += "Expenses by Category:\n"
        for cat, amt in expense_by_cat.iterrows():
            summary_text += f"{cat}: ${amt['amount']:.2f}\n"
        
        text.insert(tk.END, summary_text)
        text.config(state=tk.DISABLED)
    
    def view_chart(self):
        """Display pie chart in a new window."""
        df = self.load_data()
        if df.empty:
            messagebox.showinfo("Info", "No data available!")
            return
        
        current_month = datetime.now().strftime('%Y-%m')
        month_df = df[df['date'].str.startswith(current_month)]
        
        if month_df.empty:
            messagebox.showinfo("Info", f"No data for {current_month}!")
            return
        
        expense_by_cat = month_df[month_df['type'] == 'expense'][['category', 'amount']].groupby('category').sum()
        expense_by_cat['amount'] = abs(expense_by_cat['amount'])
        
        if expense_by_cat.empty:
            messagebox.showinfo("Info", "No expenses to chart!")
            return
        
        chart_window = tk.Toplevel(self.root)
        chart_window.title("Expenses Chart")
        chart_window.geometry("500x400")
        
        fig = Figure(figsize=(5, 4), dpi=100)
        ax = fig.add_subplot(111)
        ax.pie(expense_by_cat['amount'], labels=expense_by_cat.index, autopct='%1.1f%%')
        ax.set_title('Expenses by Category')
        
        canvas = FigureCanvasTkAgg(fig, master=chart_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
    
    def edit_delete(self):
        """Simple edit/delete: List transactions and allow selection."""
        df = self.load_data()
        if df.empty:
            messagebox.showinfo("Info", "No data available!")
            return
        
        # For simplicity, show all and allow index-based delete
        list_window = tk.Toplevel(self.root)
        list_window.title("Transactions")
        list_window.geometry("600x400")
        
        tree = ttk.Treeview(list_window, columns=('Date', 'Type', 'Category', 'Amount', 'Description'), show='headings')
        tree.heading('Date', text='Date')
        tree.heading('Type', text='Type')
        tree.heading('Category', text='Category')
        tree.heading('Amount', text='Amount')
        tree.heading('Description', text='Description')
        
        for idx, row in df.iterrows():
            tree.insert('', 'end', values=(row['date'], row['type'], row['category'], f"${row['amount']:.2f}", row['description']))
        
        tree.pack(fill=tk.BOTH, expand=True)
        
        def delete_selected():
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Select a transaction to delete!")
                return
            item = tree.item(selected[0])
            idx = tree.index(selected[0])
            if messagebox.askyesno("Confirm", f"Delete {item['values'][2]} ({item['values'][3]})?"):
                df = df.drop(idx).reset_index(drop=True)
                self.save_data(df)
                list_window.destroy()
                self.status.config(text="Transaction deleted!")
        
        tk.Button(list_window, text="Delete Selected", command=delete_selected).pack(pady=10)

def main():
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()

if __name__ == "__main__":
    main()