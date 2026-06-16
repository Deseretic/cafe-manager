"""
Система управления кафе города.
Главное окно приложения
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sys

import database as db
from ui_cafes import CafesFrame
from ui_reservations import ReservationsFrame
from ui_search import SearchFrame


class CafeManagerApp:
    """Главное приложение."""

    WINDOW_TITLE = "Система управления кафе города"
    WINDOW_MIN_SIZE = (1050, 620)

    def __init__(self):
        self.root = tk.Tk()
        self.root.title(self.WINDOW_TITLE)
        self.root.minsize(*self.WINDOW_MIN_SIZE)

        self._center_window(1100, 650)

        self.status_var = tk.StringVar(value="Готово")

        self._setup_style()

        if not self._init_database():
            return

        self._build_ui()

        self.root.mainloop()

    def _center_window(self, width, height):
        """Центрировать окно на экране."""
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        x = (screen_w - width) // 2
        y = (screen_h - height) // 2
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _setup_style(self):
        """Настройка стиля ttk."""
        style = ttk.Style()
        available_themes = style.theme_names()

        for theme in ('clam', 'vista', 'xpnative', 'winnative', 'default'):
            if theme in available_themes:
                style.theme_use(theme)
                break

        style.configure("TNotebook.Tab", padding=[15, 5], font=("Segoe UI", 10))
        style.configure("TLabel", font=("Segoe UI", 9))
        style.configure("TButton", font=("Segoe UI", 9), padding=5)
        style.configure("TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        style.configure(
            "Treeview",
            font=("Segoe UI", 9),
            rowheight=25,
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
        )
        style.configure("Status.TLabel", font=("Segoe UI", 9), foreground="#555")

    def _init_database(self):
        """Инициализация базы данных."""
        try:
            db.init_db()
            return True
        except ConnectionError as e:
            messagebox.showerror(
                "Ошибка подключения",
                f"Не удалось подключиться к PostgreSQL.\n\n"
                f"Убедитесь, что PostgreSQL запущен и параметры в config.py верны.\n\n"
                f"Подробности:\n{e}"
            )
            self.root.destroy()
            return False
        except Exception as e:
            messagebox.showerror(
                "Ошибка",
                f"Ошибка инициализации базы данных:\n{e}"
            )
            self.root.destroy()
            return False

    def _build_ui(self):
        """Построить главный интерфейс."""
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=8, pady=(8, 0))

        self.cafes_tab = CafesFrame(notebook, self.status_var)
        notebook.add(self.cafes_tab, text="  📋 Кафе  ")

        self.reservations_tab = ReservationsFrame(notebook, self.status_var)
        notebook.add(self.reservations_tab, text="  📅 Бронирование  ")

        self.search_tab = SearchFrame(notebook, self.status_var)
        notebook.add(self.search_tab, text="  🔍 Поиск  ")

        notebook.bind("<<NotebookTabChanged>>", self._on_tab_changed)

        status_frame = ttk.Frame(self.root, relief=tk.SUNKEN)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM, padx=8, pady=5)

        ttk.Label(
            status_frame,
            textvariable=self.status_var,
            style="Status.TLabel",
            anchor=tk.W,
        ).pack(fill=tk.X, padx=5, pady=2)

    def _on_tab_changed(self, event):
        """Обновить данные при переключении вкладки."""
        notebook = event.widget
        tab_index = notebook.index("current")

        if tab_index == 0:
            self.cafes_tab.refresh_table()
        elif tab_index == 1:
            self.reservations_tab.refresh_all()
        elif tab_index == 2:
            pass


if __name__ == "__main__":
    CafeManagerApp()
