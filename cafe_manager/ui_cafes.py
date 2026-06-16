"""
Вкладка Кафе — управление списком кафе.
Поля ввода, счётчик, кнопки, таблица.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import database as db


class CafesFrame(ttk.Frame):
    """Фрейм управления кафе."""

    def __init__(self, parent, status_var):
        super().__init__(parent, padding=10)
        self.status_var = status_var
        self.selected_cafe_id = None

        self._build_ui()
        self.refresh_table()


    def _build_ui(self):
        form_frame = ttk.LabelFrame(self, text=" Данные кафе ", padding=15)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        labels = [
            "Название кафе:",
            "ФИО заведующего:",
            "ФИО администратора:",
            "Количество мест:",
            "Телефон администратора:",
        ]

        ttk.Label(form_frame, text=labels[0]).pack(anchor=tk.W, pady=(0, 2))
        self.entry_name = ttk.Entry(form_frame, width=30)
        self.entry_name.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(form_frame, text=labels[1]).pack(anchor=tk.W, pady=(0, 2))
        self.entry_manager = ttk.Entry(form_frame, width=30)
        self.entry_manager.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(form_frame, text=labels[2]).pack(anchor=tk.W, pady=(0, 2))
        self.entry_admin = ttk.Entry(form_frame, width=30)
        self.entry_admin.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(form_frame, text=labels[3]).pack(anchor=tk.W, pady=(0, 2))
        self.spin_seats = ttk.Spinbox(form_frame, from_=1, to=500, width=10)
        self.spin_seats.set(50)
        self.spin_seats.pack(anchor=tk.W, pady=(0, 8))

        ttk.Label(form_frame, text=labels[4]).pack(anchor=tk.W, pady=(0, 2))
        self.entry_phone = ttk.Entry(form_frame, width=30)
        self.entry_phone.pack(fill=tk.X, pady=(0, 15))

        btn_frame = ttk.Frame(form_frame)
        btn_frame.pack(fill=tk.X)

        self.btn_add = ttk.Button(
            btn_frame, text="➕ Добавить", command=self.add_cafe
        )
        self.btn_add.pack(fill=tk.X, pady=2)

        self.btn_update = ttk.Button(
            btn_frame, text="✏️ Изменить", command=self.update_cafe,
            state=tk.DISABLED
        )
        self.btn_update.pack(fill=tk.X, pady=2)

        self.btn_delete = ttk.Button(
            btn_frame, text="🗑️ Удалить", command=self.delete_cafe,
            state=tk.DISABLED
        )
        self.btn_delete.pack(fill=tk.X, pady=2)

        self.btn_clear = ttk.Button(
            btn_frame, text="🔄 Очистить", command=self.clear_form
        )
        self.btn_clear.pack(fill=tk.X, pady=2)

        table_frame = ttk.LabelFrame(self, text=" Список кафе ", padding=10)
        table_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL)

        columns = ("id", "name", "manager", "admin", "seats", "phone")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            yscrollcommand=scroll_y.set,
            xscrollcommand=scroll_x.set,
        )

        scroll_y.config(command=self.tree.yview)
        scroll_x.config(command=self.tree.xview)

        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Название")
        self.tree.heading("manager", text="Заведующий")
        self.tree.heading("admin", text="Администратор")
        self.tree.heading("seats", text="Мест")
        self.tree.heading("phone", text="Телефон")

        self.tree.column("id", width=40, minwidth=40, anchor=tk.CENTER)
        self.tree.column("name", width=150, minwidth=100)
        self.tree.column("manager", width=150, minwidth=100)
        self.tree.column("admin", width=150, minwidth=100)
        self.tree.column("seats", width=60, minwidth=50, anchor=tk.CENTER)
        self.tree.column("phone", width=120, minwidth=80)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)

        self.tree.bind("<<TreeviewSelect>>", self.on_select)


    def _validate(self):
        """Проверить заполненность полей."""
        if not self.entry_name.get().strip():
            messagebox.showwarning("Внимание", "Введите название кафе.")
            self.entry_name.focus()
            return False
        if not self.entry_manager.get().strip():
            messagebox.showwarning("Внимание", "Введите ФИО заведующего.")
            self.entry_manager.focus()
            return False
        if not self.entry_admin.get().strip():
            messagebox.showwarning("Внимание", "Введите ФИО администратора.")
            self.entry_admin.focus()
            return False
        if not self.entry_phone.get().strip():
            messagebox.showwarning("Внимание", "Введите телефон администратора.")
            self.entry_phone.focus()
            return False
        try:
            seats = int(self.spin_seats.get())
            if seats < 1:
                raise ValueError
        except ValueError:
            messagebox.showwarning("Внимание", "Количество мест — положительное число.")
            self.spin_seats.focus()
            return False
        return True

    def add_cafe(self):
        """Добавить новое кафе."""
        if not self._validate():
            return
        try:
            cafe_id = db.add_cafe(
                name=self.entry_name.get().strip(),
                manager_name=self.entry_manager.get().strip(),
                admin_name=self.entry_admin.get().strip(),
                seats_count=int(self.spin_seats.get()),
                admin_phone=self.entry_phone.get().strip(),
            )
            self.status_var.set(f"Кафе добавлено (ID: {cafe_id})")
            self.clear_form()
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить кафе:\n{e}")

    def update_cafe(self):
        """Обновить выбранное кафе."""
        if self.selected_cafe_id is None:
            messagebox.showinfo("Информация", "Сначала выберите кафе из списка.")
            return
        if not self._validate():
            return
        try:
            db.update_cafe(
                cafe_id=self.selected_cafe_id,
                name=self.entry_name.get().strip(),
                manager_name=self.entry_manager.get().strip(),
                admin_name=self.entry_admin.get().strip(),
                seats_count=int(self.spin_seats.get()),
                admin_phone=self.entry_phone.get().strip(),
            )
            self.status_var.set(f"Кафе (ID: {self.selected_cafe_id}) обновлено")
            self.clear_form()
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обновить кафе:\n{e}")

    def delete_cafe(self):
        """Удалить выбранное кафе."""
        if self.selected_cafe_id is None:
            messagebox.showinfo("Информация", "Сначала выберите кафе из списка.")
            return
        if not messagebox.askyesno(
            "Подтверждение",
            "Удалить выбранное кафе и все его бронирования?"
        ):
            return
        try:
            db.delete_cafe(self.selected_cafe_id)
            self.status_var.set(f"Кафе (ID: {self.selected_cafe_id}) удалено")
            self.clear_form()
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить кафе:\n{e}")

    def clear_form(self):
        """Очистить форму."""
        self.selected_cafe_id = None
        self.entry_name.delete(0, tk.END)
        self.entry_manager.delete(0, tk.END)
        self.entry_admin.delete(0, tk.END)
        self.spin_seats.delete(0, tk.END)
        self.spin_seats.insert(0, "50")
        self.entry_phone.delete(0, tk.END)
        self.btn_update.config(state=tk.DISABLED)
        self.btn_delete.config(state=tk.DISABLED)
        self.btn_add.config(state=tk.NORMAL)
        self.tree.selection_remove(*self.tree.selection())
        self.status_var.set("Форма очищена")

    def on_select(self, event):
        """Обработка выбора строки в таблице."""
        selected = self.tree.selection()
        if not selected:
            return
        item = self.tree.item(selected[0])
        values = item["values"]

        self.selected_cafe_id = values[0]

        self.entry_name.delete(0, tk.END)
        self.entry_name.insert(0, values[1])

        self.entry_manager.delete(0, tk.END)
        self.entry_manager.insert(0, values[2])

        self.entry_admin.delete(0, tk.END)
        self.entry_admin.insert(0, values[3])

        self.spin_seats.delete(0, tk.END)
        self.spin_seats.insert(0, values[4])

        self.entry_phone.delete(0, tk.END)
        self.entry_phone.insert(0, values[5])

        self.btn_update.config(state=tk.NORMAL)
        self.btn_delete.config(state=tk.NORMAL)
        self.btn_add.config(state=tk.DISABLED)
        self.status_var.set(f"Выбрано кафе: {values[1]} (ID: {values[0]})")

    def refresh_table(self):
        """Обновить таблицу кафе."""
        for row in self.tree.get_children():
            self.tree.delete(row)
        try:
            cafes = db.get_all_cafes()
            for cafe in cafes:
                self.tree.insert("", tk.END, values=(
                    cafe['id'],
                    cafe['name'],
                    cafe['manager_name'],
                    cafe['admin_name'],
                    cafe['seats_count'],
                    cafe['admin_phone'],
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить кафе:\n{e}")
