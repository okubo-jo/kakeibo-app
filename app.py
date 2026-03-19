import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime

FILENAME = "kakeibo.csv"

def init_file():
    if not os.path.exists(FILENAME):
        with open(FILENAME, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["日付", "種別", "金額", "内容"])

def add_data(kind):
    amount = amount_entry.get()
    content = content_entry.get()

    if not amount.isdigit():
        messagebox.showerror("エラー", "金額は数字で入力してください")
        return

    date = datetime.now().strftime("%Y-%m-%d")

    with open(FILENAME, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([date, kind, amount, content])

    amount_entry.delete(0, tk.END)
    content_entry.delete(0, tk.END)

    update_list()
    update_total()

def update_list():
    tree.delete(*tree.get_children())

    with open(FILENAME, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            tree.insert("", tk.END, values=row)

def update_total():
    income = 0
    expense = 0

    with open(FILENAME, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            if row[1] == "収入":
                income += int(row[2])
            else:
                expense += int(row[2])

    total_label.config(
        text=f"収入合計: {income} 円   支出合計: {expense} 円   残高: {income-expense} 円"
    )

def delete_data():
    selected = tree.selection()

    if not selected:
        messagebox.showwarning("警告", "削除するデータを選択してください")
        return

    item = tree.item(selected[0])
    values = item["values"]

    rows = []
    with open(FILENAME, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        header = next(reader)
        for row in reader:
            if row != [str(v) for v in values]:
                rows.append(row)

    with open(FILENAME, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)

    update_list()
    update_total()

init_file()

root = tk.Tk()
root.title("家計簿アプリ")
root.geometry("700x500")

frame = tk.Frame(root)
frame.pack(pady=10)

tk.Label(frame, text="金額").grid(row=0, column=0)
amount_entry = tk.Entry(frame, width=15)
amount_entry.grid(row=0, column=1, padx=5)

tk.Label(frame, text="内容").grid(row=0, column=2)
content_entry = tk.Entry(frame, width=25)
content_entry.grid(row=0, column=3, padx=5)

tk.Button(frame, text="収入追加", width=12, command=lambda: add_data("収入")).grid(row=0, column=4, padx=5)
tk.Button(frame, text="支出追加", width=12, command=lambda: add_data("支出")).grid(row=0, column=5, padx=5)

columns = ("日付", "種別", "金額", "内容")
tree = ttk.Treeview(root, columns=columns, show="headings", height=15)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=120, anchor="center")

scrollbar = ttk.Scrollbar(root, orient="vertical", command=tree.yview)

tree.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
tree.pack(fill=tk.BOTH, expand=True)

tk.Button(root, text="削除", command=delete_data).pack(pady=5)

total_label = tk.Label(root, text="")
total_label.pack(pady=10)

update_list()
update_total()

root.mainloop()