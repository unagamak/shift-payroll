"""Графический интерфейс учёта смен.

Логика лежит в core.py, здесь только окна и виджеты.
"""

import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

from core import Shift, Worker, load_state, parse_attendance, parse_rate, payroll, save_state


class AttendanceDialog(tk.Toplevel):
    def __init__(self, parent, workers, shift):
        super().__init__(parent)
        self.title("Отметка: " + shift.date)
        self.result = None
        self.entries = {}
        for i, w in enumerate(workers):
            ttk.Label(self, text=f"{w.name} ({w.position})").grid(row=i, column=0, sticky="w", padx=6, pady=2)
            var = tk.StringVar(value=str(shift.attendance.get(w.name, 0.0)))
            ttk.Entry(self, textvariable=var, width=10).grid(row=i, column=1, padx=6, pady=2)
            self.entries[w.name] = var
        ttk.Button(self, text="OK", command=self._ok).grid(row=len(workers), column=0, pady=8, sticky="e")
        ttk.Button(self, text="Отмена", command=self.destroy).grid(row=len(workers), column=1, pady=8, sticky="w")

    def _ok(self):
        try:
            result = parse_attendance({name: var.get() for name, var in self.entries.items()})
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.result = result
        self.destroy()


class App:
    def __init__(self, root):
        self.root = root
        root.title("Учёт смен")
        self.workers = []
        self.shifts = []

        top = ttk.Frame(root, padding=8)
        top.pack(fill="both", expand=True)

        left = ttk.LabelFrame(top, text="Сотрудники", padding=6)
        left.pack(side="left", fill="both", expand=True, padx=(0, 6))
        right = ttk.LabelFrame(top, text="Смены", padding=6)
        right.pack(side="left", fill="both", expand=True)

        self.workers_tree = ttk.Treeview(left, columns=("name", "position", "rate"), show="headings", height=10)
        self.workers_tree.heading("name", text="Имя")
        self.workers_tree.heading("position", text="Должность")
        self.workers_tree.heading("rate", text="Ставка/час")
        self.workers_tree.column("name", width=110)
        self.workers_tree.column("position", width=110)
        self.workers_tree.column("rate", width=80)
        self.workers_tree.pack(fill="both", expand=True)

        form = ttk.Frame(left)
        form.pack(fill="x", pady=4)
        ttk.Label(form, text="Имя").grid(row=0, column=0, sticky="w")
        ttk.Label(form, text="Должность").grid(row=1, column=0, sticky="w")
        ttk.Label(form, text="Ставка").grid(row=2, column=0, sticky="w")
        self.name_var = tk.StringVar()
        self.pos_var = tk.StringVar()
        self.rate_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.name_var).grid(row=0, column=1, sticky="we")
        ttk.Entry(form, textvariable=self.pos_var).grid(row=1, column=1, sticky="we")
        ttk.Entry(form, textvariable=self.rate_var).grid(row=2, column=1, sticky="we")
        form.columnconfigure(1, weight=1)
        ttk.Button(form, text="Добавить", command=self.add_worker).grid(
            row=3, column=0, columnspan=2, sticky="we", pady=4
        )
        ttk.Button(left, text="Удалить", command=self.remove_worker).pack(fill="x")

        self.shifts_list = tk.Listbox(right, height=10)
        self.shifts_list.pack(fill="both", expand=True)
        ttk.Button(right, text="Добавить смену", command=self.add_shift).pack(fill="x", pady=2)
        ttk.Button(right, text="Отметить", command=self.mark_attendance).pack(fill="x", pady=2)

        bottom = ttk.Frame(root, padding=8)
        bottom.pack(fill="x")
        ttk.Button(bottom, text="Рассчитать", command=self.calculate).pack(side="left")
        ttk.Button(bottom, text="Сохранить", command=self.save).pack(side="left", padx=4)
        ttk.Button(bottom, text="Загрузить", command=self.load).pack(side="left", padx=4)

        self.results_tree = ttk.Treeview(bottom, columns=("name", "sum"), show="headings", height=6)
        self.results_tree.heading("name", text="Сотрудник")
        self.results_tree.heading("sum", text="К выплате")
        self.results_tree.column("name", width=160)
        self.results_tree.column("sum", width=100)
        self.results_tree.pack(fill="x", pady=6)
        self.total_var = tk.StringVar(value="Итого: 0")
        ttk.Label(bottom, textvariable=self.total_var).pack(anchor="e")

    def add_worker(self):
        name = self.name_var.get().strip()
        position = self.pos_var.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите имя")
            return
        if any(w.name == name for w in self.workers):
            messagebox.showerror("Ошибка", "Сотрудник с таким именем уже есть")
            return
        try:
            rate = parse_rate(self.rate_var.get())
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return
        self.workers.append(Worker(name, position, rate))
        self.workers_tree.insert("", "end", iid=name, values=(name, position, rate))
        self.name_var.set("")
        self.pos_var.set("")
        self.rate_var.set("")

    def remove_worker(self):
        selection = self.workers_tree.selection()
        if not selection:
            return
        name = selection[0]
        self.workers = [w for w in self.workers if w.name != name]
        self.workers_tree.delete(name)
        for shift in self.shifts:
            shift.attendance.pop(name, None)

    def add_shift(self):
        date = simpledialog.askstring("Смена", "Дата (например, 2026-11-06):")
        if not date:
            return
        if any(s.date == date for s in self.shifts):
            messagebox.showerror("Ошибка", "Такая смена уже есть")
            return
        self.shifts.append(Shift(date))
        self.shifts_list.insert("end", date)

    def mark_attendance(self):
        selection = self.shifts_list.curselection()
        if not selection:
            messagebox.showerror("Ошибка", "Сначала выберите смену")
            return
        shift = self.shifts[int(selection[0])]
        dialog = AttendanceDialog(self.root, self.workers, shift)
        self.root.wait_window(dialog)
        if dialog.result is not None:
            shift.attendance = dialog.result

    def calculate(self):
        per_person, grand = payroll(self.workers, self.shifts)
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        for name, amount in per_person.items():
            self.results_tree.insert("", "end", values=(name, amount))
        self.total_var.set(f"Итого: {grand}")

    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if not path:
            return
        save_state(path, self.workers, self.shifts)

    def load(self):
        path = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not path:
            return
        self.workers, self.shifts = load_state(path)
        for item in self.workers_tree.get_children():
            self.workers_tree.delete(item)
        for w in self.workers:
            self.workers_tree.insert("", "end", iid=w.name, values=(w.name, w.position, w.rate))
        self.shifts_list.delete(0, "end")
        for s in self.shifts:
            self.shifts_list.insert("end", s.date)


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
