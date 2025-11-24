import customtkinter as ctk
import tkinter as tk
import json
from models import Card
from utils import *
from Modules import (
    CardBody,
    CollapsibleList,
    GeneralSettings,
)
import os

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

def load_jobs(file: str = "./jobs.json"):
    with open(file, 'r', encoding="utf-8") as f:
        j = json.load(f)
        return j





# ======================================================
#   MAIN APPLICATION
# ======================================================
class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.cards = []

        self.title("Delocalizer GUI")
        self.geometry("700x600")

        #self.configure(padx=10, pady=10)

        # ==================== TAB VIEW ====================
        self.tabs = ctk.CTkTabview(self)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=10)

        self.tab1 = self.tabs.add("Delocalizer")
        self.tab2 = self.tabs.add("Settings")

        self.tab1.grid_columnconfigure(0, weight=1)
        self.tab2.grid_columnconfigure(0, weight=1)

        self.build_main_tab(self.tab1)

        ctk.CTkLabel(self.tab2, text="Lorem").pack(pady=40)
        ctk.CTkButton(self.tab2, text="Ipsum").pack()


    def build_main_tab(self, parent):
        # ================== Row 1 ==================
        row1 = ctk.CTkFrame(parent)
        row1.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        row1.grid_columnconfigure(0, weight=1)

        self.file_entry = ctk.CTkEntry(row1, placeholder_text="JSON or Video")
        self.file_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        self.submit_btn = ctk.CTkButton(row1, text="Load", command=self.select_file)
        self.submit_btn.grid(row=0, column=1)

        # ================== Row 2 ==================
        self.general_settings = GeneralSettings(parent)
        self.general_settings.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 10))
        self.general_settings.grid_columnconfigure(0, weight=1)

        # ================== Row 3 (Buttons) ==================
        row3 = ctk.CTkFrame(parent)
        row3.grid(row=2, column=0, sticky="ew", pady=(0, 10))
        row3.grid_columnconfigure((0, 1, 2, 3), weight=1)

        ctk.CTkButton(row3, text="Load").grid(row=0, column=0, padx=5)
        ctk.CTkButton(row3, text="Start", command=self.start_process).grid(row=0, column=1, padx=5)
        ctk.CTkButton(row3, text="Pause", state="disabled").grid(row=0, column=2, padx=5)
        ctk.CTkButton(row3, text="Cancel", state="disabled").grid(row=0, column=3, padx=5)

        # ================== Progress Bar ==================
        self.progress_bar = ctk.CTkProgressBar(parent)
        self.progress_bar.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        self.progress_bar.set(0)  # start empty
        self.hide_progress()

        # ================== Row 4 (Scrollable Output) ==================
        self.scroll_area = ctk.CTkScrollableFrame(parent)
        self.scroll_area.grid(row=4, column=0, sticky="nsew")
        parent.grid_rowconfigure(4, weight=1)
        parent.grid_columnconfigure(0, weight=1)
        self.scroll_area.grid_columnconfigure(0, weight=1)

        self._bind_mousewheel(self.scroll_area)

        #self.test_append()

    # =====================================================
    #   DEBUG
    # =====================================================
    def test_append(self):
        # Add three collapsible widgets, each with 3 entry/button rows
        for i in range(3):
            widget = CollapsibleList(self.scroll_area, title=f"Section {i+1}")
            widget.grid(sticky="ew", padx=10, pady=10)
            #widget.grid_columnconfigure(0, weight=1)


            row = CardBody(widget.container)
            row.grid(sticky="ew", pady=2, padx=10)

            # widget.add_row("Row 1")
            # widget.add_row("Row 2")
            # widget.add_row("Row 3")

    # =====================================================
    #   Utils
    # =====================================================
    def show_progress(self):
        self.progress_bar.grid()

    def hide_progress(self):
        self.progress_bar.grid_remove()

    def add_card(self, name):
        widget = CollapsibleList(self.scroll_area, title=f"{name}")
        widget.grid(sticky="ew", padx=10, pady=10)
        row = CardBody(widget.container)
        row.grid(sticky="ew", pady=2, padx=10)
        self.cards.append(row)

        return row

    def parse_json_card(self, json_card: dict):
        eng_options = {}
        ref_options = {}
        filename = "Default"

        if json_card["engfile"]["name"].endswith(".mkv"):
            eng_mkv_data = get_mkv_data(json_card["engfile"]["name"])
            eng_options = eng_mkv_data["subs"]
            filename = eng_mkv_data["filename"]

        if json_card["rawfile"]["name"].endswith(".mkv"):
            ref_mkv_data = get_mkv_data(json_card["rawfile"]["name"])
            ref_options = eng_mkv_data["subs"]

        return {
            "english_file": json_card["engfile"]["name"],
            "eng_sub_options": eng_options,
            "reference_file":json_card["rawfile"]["name"],
            "ref_sub_options": ref_options,
            "jap_ref":json_card["japanese"],
            "shift": json_card["shift"],
            "threshold": json_card["threshold"],
            "filename": filename,
        }

    def fetch_selected_subtitle(self, index: int, sub_options: dict):
        for i in sub_options:
            if sub_options[i] == index:
                return i
        return None

    def load_json(self, path):
        self.clear_scroll_area()
        json_file = load_jobs(path)
        
        self.general_settings.update_honorifics_field(json_file["honorifics_file"])
        self.general_settings.update_delocalize_field(json_file["delocalize_file"])
        self.general_settings.update_names_field(json_file["names_file"])

        for i in json_file["jobs"]:
            parsed_card = self.parse_json_card(i)
            card = Card.from_dict(parsed_card)

            eng_index = self.fetch_selected_subtitle(i["engfile"]["index"], parsed_card["eng_sub_options"])
            ref_index = self.fetch_selected_subtitle(i["rawfile"]["index"], parsed_card["ref_sub_options"])

            card_body = self.add_card(parsed_card["filename"])
            card_body.load_content(card, eng_index, ref_index)

    def load_mkv(self, path):
        self.clear_scroll_area()
        mkv_data = get_mkv_data(path)
        card = Card.from_dict({"english_file": mkv_data["filename"], "eng_sub_options": mkv_data["subs"]})

        card_body = self.add_card(mkv_data["filename"])
        card_body.load_eng_content(card)

    def clear_scroll_area(self):
        for widget in self.scroll_area.winfo_children():
            widget.destroy()

        self.scroll_area._parent_canvas.yview_moveto(0)
        self.cards = []

    def start_process(self):
        for i in self.cards:
            print(i.fetch_values())

    # =====================================================
    #   Actions
    # =====================================================

    def select_file(self):
        filepath = tk.filedialog.askopenfilename(filetypes=[("all", "*"), ("json", "*.json"), ("videos", "*.mkv")])
        self.file_entry.delete(0,tk.END)
        self.file_entry.insert(0,filepath)

        if filepath.endswith(".json"):
            self.load_json(filepath)
        elif filepath.endswith(".mkv"):
            self.load_mkv(filepath)
        else:
            pass

    def _bind_mousewheel(self, widget):
        # Windows / Linux
        widget.bind_all("<MouseWheel>", self._on_mousewheel)

        # macOS
        widget.bind_all("<Button-4>", self._on_mousewheel)
        widget.bind_all("<Button-5>", self._on_mousewheel)


    def _on_mousewheel(self, event):
        if event.num == 4:   # macOS scroll up
            self.scroll_area._parent_canvas.yview_scroll(-1, "units")
        elif event.num == 5: # macOS scroll down
            self.scroll_area._parent_canvas.yview_scroll(1, "units")
        else:  # Windows / Linux
            self.scroll_area._parent_canvas.yview_scroll(int(-1*(event.delta/120)), "units")


if __name__ == "__main__":
    app = App()
    app.mainloop()
