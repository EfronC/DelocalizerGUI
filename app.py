import customtkinter as ctk
import tkinter as tk
import json
from models import Card
from utils import *
from Modules import (
    CardBody,
    CollapsibleList,
    GeneralSettings,
    LogOutput
)
import os
from datetime import datetime
import time
from queue import Queue
import threading
from jobs import selector
from constants import JOB_TYPES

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

        if not os.path.exists("./logs/"):
            os.makedirs("./logs/")

        self.cards = []
        self.job_state = "idle"
        self.jobs = []

        # Logs
        self.log_queue = Queue()
        self.progress_queue = Queue()
        self.stop_event = threading.Event()
        self.worker_thread = None
        self.pause_event = threading.Event()
        self.pause_event.set()  # allow execution initially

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

        self.start_button = ctk.CTkButton(row3, text="Start", command=self.initialize_process)
        self.start_button.grid(row=0, column=0, padx=5)

        self.run_button = ctk.CTkButton(row3, text="Run")
        self.run_button.grid(row=0, column=1, padx=5)

        self.playpause_button = ctk.CTkButton(row3, text="Pause", command=self.playpause_job, state="disabled")
        self.playpause_button.grid(row=0, column=2, padx=5)

        self.cancel_button = ctk.CTkButton(row3, text="Cancel", command=self.cancel_process, state="disabled")
        self.cancel_button.grid(row=0, column=3, padx=5)

        self.set_job_state("idle")

        # ================== Progress Bar ==================
        self.progress_bar = ctk.CTkProgressBar(parent)
        self.progress_bar.grid(row=3, column=0, sticky="ew", pady=(0, 10))
        self.progress_bar.set(0)  # start empty
        self.hide_progress()

        # check the queue every 100ms
        self.after(100, self.process_log_queue)
        self.after(100, self.process_progress_queue)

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
    #   JOBS
    # =====================================================

    def start_process(self, work):
        self.show_progress()
        if self.worker_thread and self.worker_thread.is_alive():
            self.send_log("⚠ A process is already running", "warning")
            return

        self.stop_event.clear()
        self.progress_bar.set(0)

        self.set_job_state("running")
        self.send_log("Job set to RUNNING", "info")

        self.worker_thread = threading.Thread(
            target=self.run_worker_safe,
            daemon=True,
            args=(work,)
        )

        self.worker_thread.start()

    def run_worker_safe(self, work):
        try:
            selector(
                work,
                self.send_log,
                self.send_progress,
                self.stop_event,
                self.pause_event
            )

            if self.stop_event.is_set():
                self.set_job_state("cancelled")
            else:
                self.set_job_state("finished")

        except Exception as e:
            self.send_log(str(e), "error")
            self.set_job_state("error")

    def cancel_process(self):
        if self.worker_thread and self.worker_thread.is_alive():
            self.cancel_button.configure(state="disabled")
            self.stop_event.set()
            self.send_log("🛑 Cancelling job...", "warning")

    def set_job_state(self, state):
        self.job_state = state

        if state == "idle":
            self.run_button.configure(state="normal")
            self.cancel_button.configure(state="disabled")
            self.playpause_button.configure(state="disabled")
        elif state == "running":
            self.run_button.configure(state="disabled")
            self.cancel_button.configure(state="normal")
            self.playpause_button.configure(state="normal", text="Pause")
        elif state == "paused":
            self.run_button.configure(state="disabled")
            self.cancel_button.configure(state="normal")
            self.playpause_button.configure(state="normal", text="Continue")
        else:  # cancelled | finished | error
            self.run_button.configure(state="normal")
            self.cancel_button.configure(state="disabled")
            self.playpause_button.configure(state="disabled")

    def playpause_job(self):
        if self.job_state == "running":
            self.pause_event.clear()
            self.set_job_state("paused")
            self.send_log("⏸ Job paused", "warning")
        elif self.job_state == "paused":
            self.pause_event.set()
            self.set_job_state("running")
            self.send_log("▶ Job resumed", "info")
        else:
            pass

    # Logs

    def process_log_queue(self):
        if not self.winfo_exists():
            return

        while not self.log_queue.empty():
            message, level = self.log_queue.get()
            self.log.append(message, level=level, timestamp=True)

        self.after(100, self.process_log_queue)

    def process_progress_queue(self):
        while not self.progress_queue.empty():
            value = self.progress_queue.get()
            self.progress_bar.set(value)

        self.after(100, self.process_progress_queue)

    def send_log(self, message, level="info"):
        self.log_queue.put((message, level))

    def send_progress(self, value):
        self.progress_queue.put(value)

    # =====================================================
    #   Utils
    # =====================================================
    def create_log_area(self):
        self.clear_scroll_area()
        self.log = LogOutput(self.scroll_area, scrollable_parent=self.scroll_area)
        self.log.pack(fill="both", expand=True)
        self.log.append("Starting...", level="info")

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
        self.hide_progress()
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
        self.hide_progress()
        self.clear_scroll_area()
        mkv_data = get_mkv_data(path)
        card = Card.from_dict({"english_file": mkv_data["filepath"], "eng_sub_options": mkv_data["subs"]})

        card_body = self.add_card(mkv_data["filename"])
        card_body.load_eng_content(card)

    def clear_scroll_area(self):
        for widget in self.scroll_area.winfo_children():
            widget.destroy()

        self.scroll_area._parent_canvas.yview_moveto(0)
        self.cards = []

    def initialize_process(self):
        # Init variables
        self.jobs = []
        ts = round(time.time()*1000)

        # Save jobs
        for i in self.cards:
            self.jobs.append(i.fetch_values())

        honorifics = self.general_settings.get_honorifics_field()
        delocalize = self.general_settings.get_delocalize_field()
        names = self.general_settings.get_names_field()
        job_type = self.general_settings.get_job_type()

        work = {
            "key": str(ts),
            "job_type": JOB_TYPES[job_type],
            "honorifics": honorifics,
            "delocalizer": delocalize,
            "names": names,
            "jobs": self.jobs
        }

        with open(f"./logs/{ts}.json", 'w', encoding="utf8") as output:
            json.dump(work, output, ensure_ascii=False)

        self.create_log_area()
        self.start_process(work)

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
