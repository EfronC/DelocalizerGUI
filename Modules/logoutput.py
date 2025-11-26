import customtkinter as ctk
import tkinter as tk
from datetime import datetime

class LogOutput(ctk.CTkFrame):
    def __init__(self, parent, scrollable_parent=None, **kwargs):
        """
        parent = a CTkScrollableFrame
        scrollable_parent = the same CTkScrollableFrame, used for scrolling control
        """
        super().__init__(parent, **kwargs)

        self.scrollable_parent = scrollable_parent

        self.grid_columnconfigure(0, weight=1)

    def append(self, message: str, level: str = "info", timestamp: bool = False):
        try:
            if timestamp:
                now = datetime.now().strftime("%H:%M:%S")
                message = f"[{now}] {message}"

            colors = {
                "info": "white",
                "success": "green",
                "warning": "yellow",
                "error": "red"
            }

            label = ctk.CTkLabel(
                self,
                text=message,
                text_color=colors.get(level, "white"),
                anchor="w",
                justify="left"
            )

            label.pack(fill="x", padx=5, pady=2)

            # Auto-scroll to bottom (using EXISTING scrollable area)
            try:
                if self.scrollable_parent is not None and self.scrollable_parent.winfo_exists():
                    canvas = getattr(self.scrollable_parent, "_parent_canvas", None)

                    if canvas is not None and canvas.winfo_exists():
                        canvas.update_idletasks()
                        canvas.yview_moveto(1.0)
            except:
                # Prevent ANY crash from Tk destruction
                pass
        except Exception as e:
            print("Log error")

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

        if self.scrollable_parent is not None:
            self.scrollable_parent._parent_canvas.yview_moveto(0)