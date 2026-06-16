"""
Вкладка Бронирование — заказ столика на дату и время.
Combobox, DateEntry, Spinbox, Radiobutton, Text, Treeview.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from datetime import date
import database as db


class ReservationsFrame(ttk.Frame):
    """Фрейм бронирования столиков."""

    def __init__(self, parent, status_var):
        super().__init__(parent, padding=10)
        self.status_var = status_var
        self.reservation_type = tk.StringVar(value="Стандарт")
        self.cafe_map = {}

        self._build_ui()
        self.refresh_cafes()
        self.refresh_table()


    def _build_ui(self):
        form_frame = ttk.LabelFrame(self, text=" Забронировать столик ", padding=15)
        form_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        ttk.Label(form_frame, text="Кафе:").pack(anchor=tk.W, pady=(0, 2))
        self.combo_cafe = ttk.Combobox(form_frame, width=28, state="readonly")
        self.combo_cafe.pack(fill=tk.X, pady=(0, 8))
        self.combo_cafe.bind("<<ComboboxSelected>>", self.on_cafe_selected)

        ttk.Label(form_frame, text="Дата бронирования:").pack(anchor=tk.W, pady=(0, 2))
        self.date_entry = DateEntry(
            form_frame, width=15, date_pattern="dd.mm.yyyy",
            mindate=date.today(), locale="ru_RU"
        )
        self.date_entry.pack(anchor=tk.W, pady=(0, 8))

        ttk.Label(form_frame, text="Время бронирования:").pack(anchor=tk.W, pady=(0, 2))
        time_frame = ttk.Frame(form_frame)
        time_frame.pack(anchor=tk.W, pady=(0, 8))

        self.spin_hour = ttk.Spinbox(time_frame, from_=0, to=23, width=4, format="%02.0f")
        self.spin_hour.set("12")
        self.spin_hour.pack(side=tk.LEFT)

        ttk.Label(time_frame, text=" : ").pack(side=tk.LEFT)

        self.spin_minute = ttk.Spinbox(
            time_frame, values=(0, 15, 30, 45), width=4, format="%02.0f"
        )
        self.spin_minute.set("00")
        self.spin_minute.pack(side=tk.LEFT)

        ttk.Label(form_frame, text="ФИО гостя:").pack(anchor=tk.W, pady=(0, 2))
        self.entry_guest = ttk.Entry(form_frame, width=30)
        self.entry_guest.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(form_frame, text="Телефон гостя:").pack(anchor=tk.W, pady=(0, 2))
        self.entry_guest_phone = ttk.Entry(form_frame, width=30)
        self.entry_guest_phone.pack(fill=tk.X, pady=(0, 8))

        ttk.Label(form_frame, text="Количество гостей:").pack(anchor=tk.W, pady=(0, 2))
        self.spin_guests = ttk.Spinbox(form_frame, from_=1, to=50, width=6)
        self.spin_guests.set(2)
        self.spin_guests.pack(anchor=tk.W, pady=(0, 8))

        ttk.Label(form_frame, text="Тип бронирования:").pack(anchor=tk.W, pady=(0, 2))
        radio_frame = ttk.Frame(form_frame)
        radio_frame.pack(anchor=tk.W, pady=(0, 8))

        ttk.Radiobutton(
            radio_frame, text="Стандарт", variable=self.reservation_type,
            value="Стандарт"
        ).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Radiobutton(
            radio_frame, text="VIP", variable=self.reservation_type,
            value="VIP"
        ).pack(side=tk.LEFT)

        ttk.Label(form_frame, text="Примечания:").pack(anchor=tk.W, pady=(0, 2))
        self.text_notes = tk.Text(form_frame, width=30, height=3, font=("TkDefaultFont",))
        self.text_notes.pack(fill=tk.X, pady=(0, 12))

        btn_frame = ttk.Frame(form_frame)
        btn_frame.pack(fill=tk.X)

        ttk.Button(
            btn_frame, text="✅ Забронировать", command=self.make_reservation
        ).pack(fill=tk.X, pady=2)

        ttk.Button(
            btn_frame, text="❌ Отменить бронь", command=self.cancel_reservation
        ).pack(fill=tk.X, pady=2)

        ttk.Button(
            btn_frame, text="🔄 Обновить список", command=self.refresh_all
        ).pack(fill=tk.X, pady=2)

        table_frame = ttk.LabelFrame(self, text=" Бронирования ", padding=10)
        table_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        filter_frame = ttk.Frame(table_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(filter_frame, text="Фильтр по кафе:").pack(side=tk.LEFT, padx=(0, 5))
        self.combo_filter = ttk.Combobox(filter_frame, width=25, state="readonly")
        self.combo_filter.pack(side=tk.LEFT)
        self.combo_filter.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())
        ttk.Button(
            filter_frame, text="Все", width=5,
            command=self._clear_filter
        ).pack(side=tk.LEFT, padx=5)

        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL)

        columns = ("id", "cafe", "guest", "phone", "date", "time", "count", "type", "notes")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            yscrollcommand=scroll_y.set,
        )
        scroll_y.config(command=self.tree.yview)

        self.tree.heading("id", text="ID")
        self.tree.heading("cafe", text="Кафе")
        self.tree.heading("guest", text="Гость")
        self.tree.heading("phone", text="Телефон")
        self.tree.heading("date", text="Дата")
        self.tree.heading("time", text="Время")
        self.tree.heading("count", text="Кол-во")
        self.tree.heading("type", text="Тип")
        self.tree.heading("notes", text="Примечания")

        self.tree.column("id", width=35, anchor=tk.CENTER)
        self.tree.column("cafe", width=120)
        self.tree.column("guest", width=130)
        self.tree.column("phone", width=100)
        self.tree.column("date", width=80, anchor=tk.CENTER)
        self.tree.column("time", width=55, anchor=tk.CENTER)
        self.tree.column("count", width=50, anchor=tk.CENTER)
        self.tree.column("type", width=70, anchor=tk.CENTER)
        self.tree.column("notes", width=120)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)


    def refresh_cafes(self):
        """Обновить список кафе в Combobox."""
        try:
            cafes = db.get_all_cafes()
            self.cafe_map = {c['name']: c['id'] for c in cafes}
            names = list(self.cafe_map.keys())
            self.combo_cafe['values'] = names
            self.combo_filter['values'] = names
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить кафе:\n{e}")

    def on_cafe_selected(self, event):
        """При выборе кафе — обновить таблицу."""
        self.refresh_table()

    def _clear_filter(self):
        """Сбросить фильтр."""
        self.combo_filter.set("")
        self.refresh_table()

    def make_reservation(self):
        """Создать бронирование."""
        cafe_name = self.combo_cafe.get()
        if not cafe_name:
            messagebox.showwarning("Внимание", "Выберите кафе.")
            return
        if not self.entry_guest.get().strip():
            messagebox.showwarning("Внимание", "Введите ФИО гостя.")
            self.entry_guest.focus()
            return
        if not self.entry_guest_phone.get().strip():
            messagebox.showwarning("Внимание", "Введите телефон гостя.")
            self.entry_guest_phone.focus()
            return

        cafe_id = self.cafe_map.get(cafe_name)
        if cafe_id is None:
            messagebox.showerror("Ошибка", "Кафе не найдено.")
            return

        try:
            hour = int(self.spin_hour.get())
            minute = int(self.spin_minute.get())
            time_str = f"{hour:02d}:{minute:02d}:00"
            date_val = self.date_entry.get_date()
            guests = int(self.spin_guests.get())

            res_id = db.add_reservation(
                cafe_id=cafe_id,
                guest_name=self.entry_guest.get().strip(),
                guest_phone=self.entry_guest_phone.get().strip(),
                reservation_date=date_val.isoformat(),
                reservation_time=time_str,
                guests_count=guests,
                reservation_type=self.reservation_type.get(),
                notes=self.text_notes.get("1.0", tk.END).strip(),
            )
            self.status_var.set(
                f"Бронь #{res_id}: {cafe_name}, "
                f"{date_val.strftime('%d.%m.%Y')} {hour:02d}:{minute:02d}"
            )
            messagebox.showinfo(
                "Успех",
                f"Столик забронирован!\n\n"
                f"Кафе: {cafe_name}\n"
                f"Дата: {date_val.strftime('%d.%m.%Y')}\n"
                f"Время: {hour:02d}:{minute:02d}\n"
                f"Гостей: {guests}\n"
                f"Тип: {self.reservation_type.get()}"
            )
            self._clear_form()
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать бронь:\n{e}")

    def cancel_reservation(self):
        """Отменить выбранное бронирование."""
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Информация", "Выберите бронирование из списка.")
            return
        item = self.tree.item(selected[0])
        res_id = item["values"][0]

        if not messagebox.askyesno("Подтверждение", f"Отменить бронирование #{res_id}?"):
            return
        try:
            db.delete_reservation(res_id)
            self.status_var.set(f"Бронирование #{res_id} отменено")
            self.refresh_table()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось отменить бронь:\n{e}")

    def _clear_form(self):
        """Очистить форму бронирования."""
        self.entry_guest.delete(0, tk.END)
        self.entry_guest_phone.delete(0, tk.END)
        self.spin_guests.delete(0, tk.END)
        self.spin_guests.insert(0, "2")
        self.spin_hour.delete(0, tk.END)
        self.spin_hour.insert(0, "12")
        self.spin_minute.delete(0, tk.END)
        self.spin_minute.insert(0, "00")
        self.reservation_type.set("Стандарт")
        self.text_notes.delete("1.0", tk.END)

    def refresh_table(self):
        """Обновить таблицу бронирований."""
        for row in self.tree.get_children():
            self.tree.delete(row)

        filter_name = self.combo_filter.get()
        cafe_id = self.cafe_map.get(filter_name) if filter_name else None

        try:
            reservations = db.get_reservations(cafe_id=cafe_id)
            for r in reservations:
                self.tree.insert("", tk.END, values=(
                    r['id'],
                    r['cafe_name'],
                    r['guest_name'],
                    r['guest_phone'],
                    r['reservation_date'].strftime('%d.%m.%Y')
                        if hasattr(r['reservation_date'], 'strftime')
                        else str(r['reservation_date']),
                    str(r['reservation_time'])[:5],
                    r['guests_count'],
                    r.get('reservation_type', 'Стандарт'),
                    r.get('notes', ''),
                ))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить бронирования:\n{e}")

    def refresh_all(self):
        """Обновить и кафе, и бронирования."""
        self.refresh_cafes()
        self.refresh_table()
        self.status_var.set("Данные обновлены")
