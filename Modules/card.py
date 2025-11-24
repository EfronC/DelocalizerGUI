import customtkinter as ctk
import tkinter as tk
from .tooltip import CreateToolTip
from models import Card


class CardBody(ctk.CTkFrame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        vcmd = (self.register(validate_float))
        self.card_content = {
            "eng_file":"",
            "eng_options": {},
            "ref_file": "",
            "ref_options": {},
            "jap_ref": True,
            "shift": 0,
            "threshold": 0,
        }
        self.pack()

        # ======================================================
        #   ENG FILE
        # ======================================================

        self.eng_file = ctk.CTkEntry(self, width=250, placeholder_text="English source")
        self.eng_file.grid(row=0, column=0, padx=(0, 5))

        self.eng_index = ctk.CTkComboBox(self, values=[])
        self.eng_index.grid(row=0, column=1, padx=(0, 5))

        self.change_eng_btn = ctk.CTkButton(self, text="Select file", command=lambda: self.select_file(self.eng_file))
        self.change_eng_btn.grid(row=0, column=2)

        # ======================================================
        #   REFERENCE FILE
        # ======================================================

        self.reference_file = ctk.CTkEntry(self, width=250, placeholder_text="Reference file")
        self.reference_file.grid(row=1, column=0, padx=(0, 5))

        self.reference_index = ctk.CTkComboBox(self, values=[])
        self.reference_index.grid(row=1, column=1, padx=(0, 5))

        self.change_ref_btn = ctk.CTkButton(self, text="Select file", command=lambda: self.select_file(self.reference_file))
        self.change_ref_btn.grid(row=1, column=2)

        # ======================================================
        #   OPTIONS
        # ======================================================

        self.jap_ref = ctk.CTkCheckBox(self, text="Japanese reference",
                                             onvalue="on", offvalue="off")
        self.jap_ref.grid(row=2, column=0, padx=5)

        self.shift_seconds = ctk.CTkEntry(self, width=250, validate='all', validatecommand=(vcmd, '%P'))
        self.shift_seconds.insert(0, "0.0")
        self.shift_seconds.grid(row=3, column=0)
        CreateToolTip(self.shift_seconds, text = 'Shift subtitles n seconds, can be negative')

        self.threshold = ctk.CTkEntry(self, width=250, validate='all', validatecommand=(vcmd, '%P'))
        self.threshold.insert(0, "0.0")
        self.threshold.grid(row=4, column=0)
        CreateToolTip(self.threshold, text = 'Threshold to start shifting')

    def select_file(self, entry_widget):
        filepath = tk.filedialog.askopenfilename(
            filetypes=[("all", "*"), ("videos", "*.mkv"), ("subrip", "*.srt"), ("SSA", "*.ass")]
        )

        if filepath:
            entry_widget.delete(0, "end")
            entry_widget.insert(0, filepath)

    def load_eng_content(self, card: Card, eng_index: str | None = None):
        self.card_content["eng_file"] = card.english_file
        self.card_content["eng_options"] = card.eng_sub_options

        self.eng_file.delete(0, "end")
        self.eng_file.insert(0, card.english_file)

        self.eng_index.configure(values=list(card.eng_sub_options.keys()))
        if list(card.eng_sub_options.keys()):
            if eng_index:
                self.eng_index.set(eng_index)
            else:
                self.eng_index.set(list(card.eng_sub_options.keys())[0])

    def load_ref_content(self, card: Card, ref_index: str | None = None):
        self.card_content["ref_file"] = card.reference_file
        self.card_content["ref_options"] = card.ref_sub_options

        self.reference_file.delete(0, "end")
        self.reference_file.insert(0, card.reference_file)

        self.reference_index.configure(values=card.ref_sub_options.keys())
        if list(card.ref_sub_options.keys()):
            if ref_index:
                self.ref_index.set(ref_index)
            else:
                self.ref_index.set(list(card.ref_sub_options.keys())[0])

    def load_options(self, card: Card):
        self.card_content["jap_ref"] = card.jap_ref
        self.card_content["shift"] = card.shift
        self.card_content["threshold"] = card.threshold

        if card.jap_ref:
            self.jap_ref.select()
        else:
            self.jap_ref.deselect()

        self.shift_seconds.delete(0, "end")
        self.shift_seconds.insert(0, card.shift)

        self.threshold.delete(0, "end")
        self.threshold.insert(0, card.threshold)

    def load_content(self, card: Card, eng_index: str | None, ref_index: str | None):
        self.load_eng_content(card, eng_index)
        self.load_ref_content(card, ref_index)
        self.load_options(card)

    def fetch_values(self):
        return {
            "eng_file": self.eng_file.get(),
            "eng_index": self.card_content["eng_options"].get(self.eng_index.get(), 0),
            "reference_file": self.reference_file.get(),
            "reference_index": self.card_content["ref_options"].get(self.reference_index.get(), 0),
            "jap_ref": self.jap_ref.get(),
            "shift_seconds": float(self.shift_seconds.get()),
            "threshold": float(self.threshold.get()),
        }

def validate_float(value):
    if value in ("", "-", ".", "-."):
        return True
    try:
        float(value)
        return True
    except ValueError:
        return False