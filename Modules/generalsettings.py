import customtkinter as ctk
import tkinter as tk

class GeneralSettings(ctk.CTkFrame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)

        # ======================================================
        #   Job type
        # ======================================================

        self.job_type = ctk.CTkFrame(self, fg_color="transparent")
        self.job_type.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        self.job_type.grid_columnconfigure((0, 1, 2), weight=1)

        self.radio_var = ctk.StringVar(value="1")

        ctk.CTkRadioButton(self.job_type, text="Full", variable=self.radio_var, value="1").grid(row=0, column=0)
        ctk.CTkRadioButton(self.job_type, text="Honorify", variable=self.radio_var, value="2").grid(row=0, column=1)
        ctk.CTkRadioButton(self.job_type, text="Delocalize", variable=self.radio_var, value="3").grid(row=0, column=2)

        # ======================================================
        #   Honorifics
        # ======================================================

        self.honorifics_file = ctk.CTkFrame(self)
        self.honorifics_file.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        self.honorifics_file.grid_columnconfigure(0, weight=1)

        self.honorifics_entry = ctk.CTkEntry(self.honorifics_file, placeholder_text="Honorifics file")
        self.honorifics_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.honorifics_btn = ctk.CTkButton(self.honorifics_file, text="Load", command=lambda: self.select_file(self.honorifics_entry))
        self.honorifics_btn.grid(row=0, column=1)

        # ======================================================
        #   Delocalize file
        # ======================================================

        self.delocalize_file = ctk.CTkFrame(self)
        self.delocalize_file.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        self.delocalize_file.grid_columnconfigure(0, weight=1)

        self.delocalize_entry = ctk.CTkEntry(self.delocalize_file, placeholder_text="Delocalize file")
        self.delocalize_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.delocalize_btn = ctk.CTkButton(self.delocalize_file, text="Load", command=lambda: self.select_file(self.delocalize_entry))
        self.delocalize_btn.grid(row=0, column=1)

        # ======================================================
        #   Names file
        # ======================================================

        self.names_file = ctk.CTkFrame(self)
        self.names_file.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        self.names_file.grid_columnconfigure(0, weight=1)

        self.names_entry = ctk.CTkEntry(self.names_file, placeholder_text="Names file")
        self.names_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.names_btn = ctk.CTkButton(self.names_file, text="Load", command=lambda: self.select_file(self.names_entry))
        self.names_btn.grid(row=0, column=1)

    def select_file(self, entry_widget):
        filepath = tk.filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json")]
        )

        if filepath:
            entry_widget.delete(0, "end")
            entry_widget.insert(0, filepath)

    def update_honorifics_field(self, filepath):
        if filepath:
            self.honorifics_entry.delete(0, "end")
            self.honorifics_entry.insert(0, filepath)

    def update_delocalize_field(self, filepath):
        if filepath:
            self.delocalize_entry.delete(0, "end")
            self.delocalize_entry.insert(0, filepath)

    def update_names_field(self, filepath):
        if filepath:
            self.names_entry.delete(0, "end")
            self.names_entry.insert(0, filepath)

    def get_honorifics_field(self):
        return self.honorifics_entry.get()

    def get_delocalize_field(self):
        return self.delocalize_entry.get()

    def get_names_field(self):
        return self.names_entry.get()

    def get_job_type(self):
        return self.radio_var.get()