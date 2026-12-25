import tkinter as tk
from Managers.config import Font, DEFAULT_FONT
from collections.abc import Callable


class TkinterManager:
    def __init__(self) -> None:
        self.window = tk.Tk()

    def set_title(self, title: str) -> None:
        self.window.title(title)

    def add_label(
        self,
        text: str,
        font: Font = DEFAULT_FONT,
        parent: tk.Misc | None = None,
        **grid_options,
    ) -> tk.Label:
        label = tk.Label(
            self._resolve_parent(parent),
            text=text,
            font=font,
        )
        label.grid(**grid_options)
        return label

    def add_button(
        self,
        text: str,
        command: Callable[[], None],
        font: Font = DEFAULT_FONT,
        parent: tk.Misc | None = None,
        **grid_options,
    ) -> tk.Button:
        button = tk.Button(
            self._resolve_parent(parent), text=text, command=command, font=font
        )
        button.grid(**grid_options)
        return button

    def add_text_box(
        self,
        height: int = 3,
        width: int = 30,
        font: Font = DEFAULT_FONT,
        parent: tk.Misc | None = None,
        **grid_options,
    ) -> tk.Text:
        text_box = tk.Text(
            self._resolve_parent(parent), height=height, width=width, font=font
        )
        text_box.grid(**grid_options)
        return text_box

    def configure_window(
        self,
        width: int,
        height: int,
        min_width: int = 800,
        min_height: int = 520,
        max_width: int | None = None,
        max_height: int | None = None,
    ) -> None:
        self.window.geometry(f"{width}x{height}")
        self.window.minsize(min_width, min_height)

        if max_width is not None and max_height is not None:
            self.window.maxsize(max_width, max_height)

    def add_frame(
        self,
        bg: str = "",
        parent: tk.Misc | None = None,
        width: int | None = None,
        **grid_options,
    ) -> tk.Frame:
        frame = tk.Frame(self._resolve_parent(parent))
        frame.configure(bg=bg)
        if width is not None:
            # Keep a fixed width. A frame with no propagation and no size is never shown.
            frame.configure(width=width, height=1)
            frame.grid_propagate(False)
        frame.grid(**grid_options)
        return frame

    def _resolve_parent(self, parent: tk.Misc | None) -> tk.Misc:
        if parent is None:
            return self.window
        else:
            return parent

    def set_row_weight(
        self, row: int, weight: int, parent: tk.Misc | None = None
    ) -> None:
        self._resolve_parent(parent).grid_rowconfigure(row, weight=weight)

    def set_column_weight(
        self, column: int, weight: int, parent: tk.Misc | None = None
    ) -> None:
        self._resolve_parent(parent).grid_columnconfigure(column, weight=weight)

    def run(self) -> None:
        self.window.mainloop()
