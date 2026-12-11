import tkinter as tk
from logic.converter import convert_to_morse, convert_from_morse
from logic.morse_data import MORSE_CODE, MORSE_CODE_REVERSE


class MorseConverterUI:
    def __init__(self, ui_manager):
        self.ui = ui_manager
        self.is_text_to_morse = True

        self.ui.set_title("Morse Code Converter")
        self.create_headers()
        self.create_input_section()
        self.create_buttons()
        self.create_output_section()
        self.ui.window.columnconfigure(0, weight=1, uniform="col")
        self.ui.window.columnconfigure(1, weight=1, uniform="col")

    def create_headers(self):
        self.ui.add_label(
            "Welcome to Morse Converter!",
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            pady=(0, 20),
        )

        self.direction_label = self.ui.add_label(
            "Text → Morse",
            row=1,
            column=0,
            sticky="w",
            padx=(20, 0),
            pady=(0, 5),
            columnspan=1,
        )

    def create_input_section(self):
        self.input_label = self.ui.add_label(
            "Enter text to convert: ",
            row=2,
            column=0,
            columnspan=1,
            sticky="w",
            padx=(20, 0),
        )

        self.input_text_box = self.ui.add_text_box(
            row=3,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 15),
            columnspan=2,
        )

    def create_output_section(self):
        self.output_label = self.ui.add_label(
            "Morse code:",
            row=5,
            column=0,
            sticky="w",
            padx=(20, 0),
            pady=(0, 5),
            columnspan=2,
        )
        self.output_text_box = self.ui.add_text_box(
            row=6,
            column=0,
            sticky="ew",
            padx=20,
            pady=(0, 15),
            columnspan=2,
        )

    def create_buttons(self):
        self.ui.add_button(
            "Convert",
            command=self.convert,
            row=4,
            column=0,
            columnspan=1,
            sticky="ew",
            padx=(20, 5),
            pady=(0, 15),
        )
        self.ui.add_button(
            "Clear",
            command=self.clear,
            row=4,
            column=1,
            columnspan=1,
            sticky="ew",
            pady=(0, 15),
            padx=(5, 20),
        )

        self.copy_button = self.ui.add_button(
            "Copy",
            command=self.copy,
            row=7,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=20,
            pady=(0, 15),
        )

        self.swap_button = self.ui.add_button(
            "⇄ Swap",
            command=self.swap,
            row=1,
            column=1,
            sticky="e",
            padx=20,
            pady=(0, 5),
        )

    def show_output(self, text: str) -> None:
        self.output_text_box.config(state="normal")
        self.output_text_box.delete("1.0", "end")
        self.output_text_box.insert("1.0", text)
        self.output_text_box.config(state="disabled")

    def convert(self):
        text = self.input_text_box.get("1.0", "end").strip()
        if self.is_text_to_morse:
            morse = convert_to_morse(text, MORSE_CODE)
            self.show_output(morse)
        else:
            text = convert_from_morse(text, MORSE_CODE_REVERSE)
            self.show_output(text.title())

    def clear(self):
        self.input_text_box.delete("1.0", "end")
        self.show_output("")

    def copy(self):
        morse = self.output_text_box.get("1.0", "end").strip()
        if not morse:
            return

        self.ui.window.clipboard_clear()
        self.ui.window.clipboard_append(morse)
        self.copy_button.config(text="Copied! ✓")
        self.ui.window.after(1500, lambda: self.copy_button.config(text="Copy"))

    def swap(self):
        if self.is_text_to_morse:
            self.direction_label.config(text="Morse → Text")
            self.input_text_box.delete("1.0", "end")
            self.output_text_box.config(state="normal")
            self.output_text_box.delete("1.0", "end")
            self.output_text_box.config(state="disabled")
            self.input_label.config(text="Enter Morse Code to Convert")
            self.output_label.config(text="Text: ")
        else:
            self.direction_label.config(text="Text → Morse")
            self.input_text_box.delete("1.0", "end")
            self.output_text_box.config(state="normal")
            self.output_text_box.delete("1.0", "end")
            self.output_text_box.config(state="disabled")
            self.input_label.config(text="Enter Text to Convert")
            self.output_label.config(text="Morse Code: ")
        self.is_text_to_morse = not self.is_text_to_morse
