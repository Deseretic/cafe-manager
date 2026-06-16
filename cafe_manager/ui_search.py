"""
Вкладка Поиск — поиск кафе по разным критериям.
Entry, Radiobutton, Checkbutton, Button, Treeview, Label.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import database as db


class SearchFrame(ttk.Frame):
    """Фрейм поиска по базе данных."""

    def __init__(self, parent, status_var):
        super().__init__(parent, padding=10)
        self.status_var = status_var
        self.search_field = tk.StringVar(value="all")
        self.only_with_reservations = tk.BooleanVar(value=False)

        self._build_ui()


    def _build_ui(self):
        search_frame = ttk.LabelFrame(self, text=" Параметры поиска ", padding=15)
        search_frame.pack(fill=tk.X, pady=(0, 10))

        row1 = ttk.Frame(search_frame)
        row1.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(row1, text="Поисковый запрос:").pack(side=tk.LEFT, padx=(0, 5))
        self.entry_query = ttk.Entry(row1, width=40)
        self.entry_query.pack(side=tk.LEFT, padx=(0, 10), fill=tk.X, expand=True)
        self.entry_query.bind("<Return>", lambda e: self.do_search())

        self.btn_search = ttk.Button(
            row1, text="🔍 Найти", command=self.do_search
        )
        self.btn_search.pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            row1, text="🔄 Сброс", command=self.clear_search
        ).pack(side=tk.LEFT)

        row2 = ttk.Frame(search_frame)
        row2.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(row2, text="Искать по:").pack(side=tk.LEFT, padx=(0, 10))

        fields = [
            ("Все поля", "all"),
            ("Название кафе", "name"),
            ("ФИО заведующего", "manager"),
            ("ФИО администратора", "admin"),
        ]
        for text, value in fields:
            ttk.Radiobutton(
                row2, text=text, variable=self.search_field, value=value
            ).pack(side=tk.LEFT, padx=(0, 12))

        row3 = ttk.Frame(search_frame)
        row3.pack(fill=tk.X)

        ttk.Checkbutton(
            row3, text="Только кафе с бронированиями",
            variable=self.only_with_reservations
        ).pack(side=tk.LEFT)

        self.label_count = ttk.Label(row3, text="", foreground="gray")
        self.label_count.pack(side=tk.RIGHT)

        result_frame = ttk.LabelFrame(self, text=" Результаты поиска ", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True)

        scroll_y = ttk.Scrollbar(result_frame, orient=tk.VERTICAL)
        scroll_x = ttk.Scrollbar(result_frame, orient=tk.HORIZONTAL)

        columns = ("id", "name", "manager", "admin", "seats", "phone")
        self.tree = ttk.Treeview(
            result_frame,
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
        self.tree.column("name", width=180, minwidth=100)
        self.tree.column("manager", width=180, minwidth=100)
        self.tree.column("admin", width=180, minwidth=100)
        self.tree.column("seats", width=60, minwidth=50, anchor=tk.CENTER)
        self.tree.column("phone", width=130, minwidth=80)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)


    def do_search(self):
        """Выполнить поиск."""
        query = self.entry_query.get().strip()
        field = self.search_field.get()
        only_reserv = self.only_with_reservations.get()

        try:
            results = db.search_cafes(
                query=query,
                field=field,
                only_with_reservations=only_reserv,
            )
            for row in self.tree.get_children():
                self.tree.delete(row)

            for cafe in results:
                self.tree.insert("", tk.END, values=(
                    cafe['id'],
                    cafe['name'],
                    cafe['manager_name'],
                    cafe['admin_name'],
                    cafe['seats_count'],
                    cafe['admin_phone'],
                ))

            count = len(results)
            self.label_count.config(
                text=f"Найдено: {count} {self._plural(count)}"
            )
            self.status_var.set(
                f"Поиск: '{query}' — найдено {count} {self._plural(count)}"
            )
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка поиска:\n{e}")

    def clear_search(self):
        """Сбросить поиск."""
        self.entry_query.delete(0, tk.END)
        self.search_field.set("all")
        self.only_with_reservations.set(False)
        for row in self.tree.get_children():
            self.tree.delete(row)
        self.label_count.config(text="")
        self.status_var.set("Поиск сброшен")

    @staticmethod
    def _plural(n):
        """Склонение слова 'запись'."""
        if 11 <= n % 100 <= 19:
            return "записей"
        last = n % 10
        if last == 1:
            return "запись"
        if 2 <= last <= 4:
            return "записи"
        return "записей"
