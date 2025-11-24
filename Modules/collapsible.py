import customtkinter as ctk
import tkinter as tk

class CollapsibleList(ctk.CTkFrame):
    def __init__(self, master, title="Section", *args, **kwargs):
        super().__init__(master, *args, **kwargs)

        self.is_open = False
        self.rows = []

        # Header toggle button
        self.toggle_btn = ctk.CTkButton(
            self,
            text=f"▼ {title}",
            anchor="w",
            command=self.toggle,
            width=200,
            height=32
        )
        self.toggle_btn.grid(row=0, column=0, sticky="ew")

        # Content frame (hidden initially)
        self.container = ctk.CTkFrame(self)

    def toggle(self):
        if self.is_open:
            self.container.grid_forget()
            self.toggle_btn.configure(
                text=self.toggle_btn.cget("text").replace("▲", "▼")
            )
            self.is_open = False
        else:
            self.container.grid(row=1, column=0, sticky="ew", pady=(5, 0))
            self.toggle_btn.configure(
                text=self.toggle_btn.cget("text").replace("▼", "▲")
            )
            self.is_open = True
