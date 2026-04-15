import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime

FILENAME = "kakeibo.csv"

#CSVファイルがなければ、新しく作って見出しを書く

def init_file():
    if not os.path.exists(FILENAME):    #CSVファイルがなければ実行する
        with open(FILENAME, "w", newline="", encoding="utf-8") as f:    #"w"は書き込みモード、"utf-8"は日本語対応
            writer = csv.writer(f)
            writer.writerow(["日付", "種別", "金額", "内容"])

# 家計簿に新しいデータ（収入・支出）を追加する

def add_data(kind): #kindは収入や支出などの種類を表す
    
    # amountは「額」のこと 
    # amount_entryは金額の入力欄を追加
    # content(コンテンツ)は「中身」や「内容」のこと
    # content_entryは内容（メモ）の入力欄を追加
    amount = amount_entry.get()
    content = content_entry.get()

    # isdigit()は文字列がすべて数字で入力されているかを判定するメソッド
    # 数字でなければエラーを表示して処理を中断させる
    if not amount.isdigit():
        messagebox.showerror("エラー", "金額は数字で入力してください")
        return

    #現在の日付を取得する
    #「strftime」とは日付や時刻データを指定したフォーマット（形式）の文字列に変換する関数
    #%Yが年、%mが月、%dが日
    date = datetime.now().strftime("%Y-%m-%d")

    with open(FILENAME, "a", newline="", encoding="utf-8") as f:    #open(..., "a")はデータを後ろに追加する
        writer = csv.writer(f)                                      #csv.writer(f)でCSV形式で書き込む準備をする
        writer.writerow([date, kind, amount, content])              #writer.writerow([...])で1行データを書き込む

    #次に入力しやすいように、入力欄を空（削除）する
    amount_entry.delete(0, tk.END)
    content_entry.delete(0, tk.END)

    #データを追加した後に画面を最新状態にするために、一覧表示と合計金額を更新する
    update_list()
    update_total()

def update_list():
    #treeは「表(Treeview)」のこと
    #get_children()で表の中にあるすべての行を取得する
    #delete(*)で行を全て削除する
    tree.delete(*tree.get_children())

    #CSVファイルを読み込みモードで開く

    with open(FILENAME, "r", encoding="utf-8") as f:    #"r"は読み込みモード(read)のこと
        reader = csv.reader(f)
        next(reader)                                    #next(reader)で一行目(日付,種別,金額,内容)をスキップする
    
    #データを一行ずつ取り出す
    #tree.insert()で表に一行追加し、values=rowで一行データをそのまま表示する
        for row in reader:
            tree.insert("", tk.END, values=row)

#合計金額を更新する関数
def update_total():
    income = 0     #incomeは「収入の合計」
    expense = 0    #expenseは「支出の合計」

    with open(FILENAME, "r", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader)
        for row in reader:
            if row[1] == "収入":         #入力された値が収入か支出か種別する
                income += int(row[2])   #収入ならば金額を足して、更新する
            else:
                expense += int(row[2])  #それ以外は支出として足して、更新する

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

def edit_data(event):
    global selected_item

    selected = tree.selection()
    if not selected:
        return

    selected_item = selected[0]
    values = tree.item(selected_item, "values")

    amount_entry.delete(0, tk.END)
    amount_entry.insert(0, values[2])

    content_entry.delete(0, tk.END)
    content_entry.insert(0, values[3])

selected_item = None

def update_data():
    global selected_item

    if selected_item is None:
        messagebox.showwarning("警告", "編集するデータを選択してください")
        return

    amount = amount_entry.get()
    content = content_entry.get()

    if not amount.isdigit():
        messagebox.showerror("エラー", "金額は数字で入力してください")
        return

    item_values = tree.item(selected_item, "values")
    date = item_values[0]
    kind = item_values[1]

    tree.item(selected_item, values=(date, kind, amount, content))

    rows = []
    for item in tree.get_children():
        rows.append(tree.item(item)["values"])

    with open(FILENAME, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["日付", "種別", "金額", "内容"])
        writer.writerows(rows)

    amount_entry.delete(0, tk.END)
    content_entry.delete(0, tk.END)

    selected_item = None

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
tk.Button(frame, text="更新", width=10, command=update_data).grid(row=0, column=6, padx=5)

columns = ("日付", "種別", "金額", "内容")
tree = ttk.Treeview(root, columns=columns, show="headings", height=15)

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=120, anchor="center")

scrollbar = ttk.Scrollbar(root, orient="vertical", command=tree.yview)

tree.configure(yscrollcommand=scrollbar.set)

scrollbar.pack(side="right", fill="y")
tree.pack(fill=tk.BOTH, expand=True)
tree.bind("<Double-1>", edit_data)

tk.Button(root, text="削除", command=delete_data).pack(pady=5)

total_label = tk.Label(root, text="")
total_label.pack(pady=10)

update_list()
update_total()

root.mainloop()