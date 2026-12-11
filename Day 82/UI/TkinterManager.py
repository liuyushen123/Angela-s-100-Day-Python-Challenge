import tkinter as tk


class TkinterManager:
    def __init__(self):
        self.window = tk.Tk()

    def set_title(self, title: str) -> None:
        self.window.title(title)

    def add_label(self, text: str, font=("Arial", 12), **grid_options) -> tk.Label:
        label = tk.Label(
            self.window,
            text=text,
            font=font,
        )
        label.grid(**grid_options)
        return label

    def add_button(self, text: str, command, font=("Arial", 12), **grid_options):
        button = tk.Button(self.window, text=text, command=command, font=font)
        button.grid(**grid_options)
        return button

    def add_text_box(
        self,
        height: int = 3,
        width: int = 30,
        font: tuple = ("Arial", 12),
        **grid_options,
    ) -> tk.Text:
        text_box = tk.Text(self.window, height=height, width=width, font=font)
        text_box.grid(**grid_options)
        return text_box

    def run(self):
        self.window.mainloop()
