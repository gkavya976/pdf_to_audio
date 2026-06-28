import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox
import fitz
from gtts import gTTS
import threading
import os
import time
import pygame


class PDFAudioProMax:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF Audiobook Pro MAX")
        self.root.geometry("850x520")
        self.root.resizable(False, False)

        self.file_path = ""
        self.output_folder = os.getcwd()
        self.audio_file = "audiobook.mp3"

        pygame.mixer.init()

        # ================= HEADER =================
        header = ttk.Frame(root, bootstyle="dark")
        header.pack(fill=X)

        ttk.Label(
            header,
            text="📘 PDF → AUDIOBOOK PRO MAX",
            font=("Segoe UI", 18, "bold"),
            bootstyle="inverse-dark"
        ).pack(pady=15)

        # ================= MAIN CARD =================
        card = ttk.Frame(root, padding=20)
        card.pack(pady=20, padx=30, fill=BOTH, expand=True)

        # FILE SECTION
        self.file_label = ttk.Label(card, text="No PDF selected", font=("Segoe UI", 12))
        self.file_label.pack(pady=10)

        btn_row = ttk.Frame(card)
        btn_row.pack(pady=10)

        ttk.Button(btn_row, text="📂 Select PDF", bootstyle="primary", command=self.select_file).grid(row=0, column=0, padx=10)
        ttk.Button(btn_row, text="📁 Output Folder", bootstyle="secondary", command=self.select_folder).grid(row=0, column=1, padx=10)

        # SETTINGS
        settings = ttk.Frame(card)
        settings.pack(pady=15)

        ttk.Label(settings, text="Language:").grid(row=0, column=0, padx=5)
        self.lang = ttk.Combobox(settings, values=["en", "hi", "te"], width=5)
        self.lang.set("en")
        self.lang.grid(row=0, column=1, padx=10)

        # ACTION BUTTONS
        action = ttk.Frame(card)
        action.pack(pady=20)

        ttk.Button(action, text="🎧 Convert", bootstyle="success", command=self.start_convert).grid(row=0, column=0, padx=10)
        ttk.Button(action, text="▶ Play", bootstyle="info", command=self.play_audio).grid(row=0, column=1, padx=10)
        ttk.Button(action, text="⏸ Pause", bootstyle="warning", command=self.pause_audio).grid(row=0, column=2, padx=10)

        # STATUS
        self.status = ttk.Label(card, text="Ready", bootstyle="info")
        self.status.pack(pady=10)

        # PROGRESS BAR
        self.progress = ttk.Progressbar(card, mode="indeterminate", bootstyle="success-striped")
        self.progress.pack(fill=X, pady=10)

        # HISTORY BOX
        ttk.Label(card, text="History:", font=("Segoe UI", 11, "bold")).pack(pady=5)

        self.history = ttk.Text(card, height=6)
        self.history.pack(fill=X)

    # ================= FILE =================
    def select_file(self):
        self.file_path = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if self.file_path:
            self.file_label.config(text=os.path.basename(self.file_path))

    def select_folder(self):
        self.output_folder = filedialog.askdirectory()
        if self.output_folder:
            messagebox.showinfo("Selected", f"Output Folder:\n{self.output_folder}")

    # ================= CONVERT =================
    def start_convert(self):
        if not self.file_path:
            messagebox.showerror("Error", "Select PDF first!")
            return

        self.progress.start()
        self.status.config(text="Converting...")

        threading.Thread(target=self.convert).start()

    def convert(self):
        try:
            text = ""
            doc = fitz.open(self.file_path)

            for page in doc:
                text += page.get_text()

            if not text.strip():
                self.progress.stop()
                self.status.config(text="No text found ❌")
                return

            self.audio_file = os.path.join(self.output_folder, "audiobook.mp3")

            tts = gTTS(text=text, lang=self.lang.get())
            tts.save(self.audio_file)

            self.progress.stop()
            self.status.config(text="Conversion Done ✔")

            self.history.insert("end", f"Converted: {self.file_path}\n")

            messagebox.showinfo("Success", "Audio Created Successfully!")

        except Exception as e:
            self.progress.stop()
            messagebox.showerror("Error", str(e))

    # ================= AUDIO CONTROL =================
    def play_audio(self):
        try:
            pygame.mixer.music.load(self.audio_file)
            pygame.mixer.music.play()
            self.status.config(text="Playing ▶")
        except:
            messagebox.showerror("Error", "No audio found!")

    def pause_audio(self):
        pygame.mixer.music.pause()
        self.status.config(text="Paused ⏸")


# ================= RUN =================
if __name__ == "__main__":
    root = ttk.Window(themename="superhero")
    app = PDFAudioProMax(root)
    root.mainloop()