import tkinter as tk
from collections.abc import Callable
from datetime import date
from tkinter import ttk

from database import storage
from Managers.config import DEFAULT_FONT

BG = "#FFFFFF"
ERROR = "#C62828"
SUCCESS = "#2E7D32"


class AddIncomePage(tk.Frame):
    """Form that saves one record to the CSV through storage.add_record."""

    def __init__(self, parent: tk.Misc, on_saved: Callable[[], None] | None = None) -> None:
        super().__init__(parent, bg=BG, padx=32, pady=24)
        self.on_saved = on_saved

        tk.Label(self, text="添加记录", font=(DEFAULT_FONT[0], 18, "bold"), bg=BG).grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, 16)
        )

        self.date_entry = self._add_entry("日期", row=1)
        self.date_entry.insert(0, date.today().isoformat())

        tk.Label(self, text="类型", font=DEFAULT_FONT, bg=BG).grid(row=2, column=0, sticky="w", pady=6)
        self.source_box = ttk.Combobox(self, values=storage.SOURCES, state="readonly", width=18)
        self.source_box.set(storage.SOURCES[0])
        self.source_box.grid(row=2, column=1, sticky="w", pady=6)

        self.amount_entry = self._add_entry("金额 ($)", row=3)

        tk.Label(self, text="备注", font=DEFAULT_FONT, bg=BG).grid(row=4, column=0, sticky="nw", pady=6)
        self.note_box = tk.Text(self, height=4, width=40, font=DEFAULT_FONT, wrap="word")
        self.note_box.grid(row=4, column=1, sticky="w", pady=6)

        tk.Label(
            self, text="休息日：类型选 Tips，金额填 0", font=(DEFAULT_FONT[0], 10), fg="#666666", bg=BG
        ).grid(row=5, column=1, sticky="w")

        ttk.Button(self, text="保存", command=self.save).grid(row=6, column=1, sticky="w", pady=(16, 8))
        self.status = tk.Label(self, text="", font=DEFAULT_FONT, bg=BG, justify="left")
        self.status.grid(row=7, column=0, columnspan=2, sticky="w")

        self.amount_entry.bind("<Return>", lambda _event: self.save())

    def _add_entry(self, label: str, row: int) -> tk.Entry:
        tk.Label(self, text=label, font=DEFAULT_FONT, bg=BG).grid(row=row, column=0, sticky="w", pady=6, padx=(0, 16))
        entry = tk.Entry(self, font=DEFAULT_FONT, width=20)
        entry.grid(row=row, column=1, sticky="w", pady=6)
        return entry

    def save(self) -> None:
        try:
            record = storage.Record(
                day=storage.parse_date(self.date_entry.get()),
                source=self.source_box.get(),
                amount=storage.parse_amount(self.amount_entry.get()),
                note=self.note_box.get("1.0", "end-1c"),
            )
            storage.add_record(record)
        except ValueError as error:
            self._show(str(error), ERROR)
            return
        except OSError as error:
            self._show(f"保存失败：{error}", ERROR)
            return

        self._show(f"已保存：{record.day}  {record.source}  ${record.amount:,.2f}", SUCCESS)
        self.amount_entry.delete(0, "end")
        self.note_box.delete("1.0", "end")
        self.amount_entry.focus_set()
        if self.on_saved:
            self.on_saved()

    def _show(self, message: str, color: str) -> None:
        self.status.config(text=message, fg=color)
