import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog
from tkinterdnd2 import TkinterDnD, DND_FILES
import os
import subprocess
import threading
import sys
import zipfile
import urllib.request
import traceback
import shutil

# Setup GUI Theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# Subclass TkinterDnD.Tk to allow drag and drop while using customtkinter
class Tk(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

class App(Tk):
    def __init__(self):
        super().__init__()

        self.title("RTX VSR Upscaler (by NVIDIA scale_cuda)")
        self.geometry("600x550")
        self.resizable(False, False)

        # Variables
        self.input_file = tk.StringVar()
        self.output_file = tk.StringVar()
        self.resolution_var = tk.StringVar(value="1920x1080")
        # Quality isn't used directly in scale_cuda superres because driver handles it,
        # but kept the slider for user preference in case of future parameter support.
        self.quality_var = tk.IntVar(value=4)
        self.preset_var = tk.StringVar(value="p4")

        # UI Construction
        self.create_widgets()

        # Setup Drag and Drop
        self.drop_target_register(DND_FILES)
        self.dnd_bind('<<Drop>>', self.drop_file)

    def create_widgets(self):
        # File Selection
        frame_file = ctk.CTkFrame(self)
        frame_file.pack(pady=20, padx=20, fill="x")

        lbl_input = ctk.CTkLabel(frame_file, text="Input Video:")
        lbl_input.grid(row=0, column=0, padx=10, pady=10, sticky="e")
        ent_input = ctk.CTkEntry(frame_file, textvariable=self.input_file, width=300, state="readonly", placeholder_text="Drag & Drop video here...")
        ent_input.grid(row=0, column=1, padx=10, pady=10)
        btn_input = ctk.CTkButton(frame_file, text="Browse", command=self.browse_file)
        btn_input.grid(row=0, column=2, padx=10, pady=10)

        # Settings
        frame_settings = ctk.CTkFrame(self)
        frame_settings.pack(pady=10, padx=20, fill="x")

        # Resolution
        lbl_res = ctk.CTkLabel(frame_settings, text="Output Resolution:")
        lbl_res.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        res_options = ["1920x1080", "2560x1440", "3840x2160"]
        opt_res = ctk.CTkOptionMenu(frame_settings, values=res_options, variable=self.resolution_var)
        opt_res.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        # Quality (Mainly placeholder/UI artifact as scale_cuda uses driver default VSR level)
        lbl_qual = ctk.CTkLabel(frame_settings, text="VSR Quality (1-4):")
        lbl_qual.grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.lbl_qual_val = ctk.CTkLabel(frame_settings, text=str(self.quality_var.get()))
        self.lbl_qual_val.grid(row=1, column=2, padx=10, pady=10, sticky="w")
        slider_qual = ctk.CTkSlider(frame_settings, from_=1, to=4, number_of_steps=3, variable=self.quality_var, command=self.update_quality_lbl)
        slider_qual.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        # Preset
        lbl_preset = ctk.CTkLabel(frame_settings, text="NVENC Preset:")
        lbl_preset.grid(row=2, column=0, padx=10, pady=10, sticky="w")
        preset_options = ["p1 (Fastest)", "p2", "p3", "p4 (Default)", "p5", "p6", "p7 (Slowest, Best Quality)"]
        opt_preset = ctk.CTkOptionMenu(frame_settings, values=preset_options, command=self.update_preset_var)
        opt_preset.set("p4 (Default)")
        opt_preset.grid(row=2, column=1, padx=10, pady=10, sticky="w")

        # Log
        self.txt_log = ctk.CTkTextbox(self, height=150)
        self.txt_log.pack(pady=10, padx=20, fill="both", expand=True)
        self.log_thread_safe("[Info] Ready. Drag and drop a video file anywhere in the window.")

        # Start Button
        self.btn_start = ctk.CTkButton(self, text="Start Upscaling", command=self.start_process, height=40, font=("Arial", 16, "bold"))
        self.btn_start.pack(pady=20, padx=20, fill="x")

    def log_thread_safe(self, message):
        """Thread-safe logging by scheduling the update on the main thread."""
        self.after(0, self._log_internal, message)

    def _log_internal(self, message):
        self.txt_log.insert(tk.END, message + "\n")
        self.txt_log.see(tk.END)

    def set_start_button_state_thread_safe(self, state):
        """Thread-safe button state toggle."""
        self.after(0, lambda: self.btn_start.configure(state=state))

    def browse_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4 *.mkv *.mov *.avi")])
        if filepath:
            self.input_file.set(filepath)

    def drop_file(self, event):
        # Handle curly braces added by TkinterDnD when paths have spaces
        filepath = event.data.strip('{}')
        self.input_file.set(filepath)
        self.log_thread_safe(f"[Info] File dropped: {filepath}")

    def update_quality_lbl(self, value):
        self.lbl_qual_val.configure(text=str(int(value)))

    def update_preset_var(self, choice):
        # Extract the 'pX' part
        self.preset_var.set(choice.split(" ")[0])

    def check_and_download_ffmpeg(self):
        ffmpeg_exe = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"

        # Check system PATH or local directory
        if shutil.which(ffmpeg_exe) or os.path.exists(ffmpeg_exe):
            self.log_thread_safe("[Info] FFmpeg found.")
            return True

        self.log_thread_safe("[Info] FFmpeg not found. Attempting to download...")
        try:
            url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
            zip_path = "ffmpeg_temp.zip"

            def download_progress(count, block_size, total_size):
                # We can't log progress too much or we'll spam the text box, so only a few updates
                percent = int(count * block_size * 100 / total_size)
                if percent in [25, 50, 75]:
                    pass # Or log it if desired, e.g., self.log_thread_safe(f"Downloading... {percent}%")

            self.log_thread_safe(f"Downloading from {url}...")
            urllib.request.urlretrieve(url, zip_path, reporthook=download_progress)

            self.log_thread_safe("Extracting FFmpeg...")
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                for file_info in zip_ref.infolist():
                    if file_info.filename.endswith('ffmpeg.exe'):
                        file_info.filename = 'ffmpeg.exe'
                        zip_ref.extract(file_info, '.')

            if os.path.exists('ffmpeg.exe'):
                 self.log_thread_safe("[Success] FFmpeg downloaded and extracted.")
                 if os.path.exists(zip_path):
                     os.remove(zip_path)
                 return True
            else:
                 self.log_thread_safe("[Error] Failed to locate ffmpeg.exe after extraction.")
                 return False

        except Exception as e:
            self.log_thread_safe(f"[Error] Failed to download FFmpeg: {str(e)}")
            return False

    def start_process(self):
        if not self.input_file.get():
            self.log_thread_safe("[Error] Please select an input file.")
            return

        self.btn_start.configure(state="disabled")
        threading.Thread(target=self.run_ffmpeg, daemon=True).start()

    def run_ffmpeg(self):
        try:
            if os.name == 'nt' and not self.check_and_download_ffmpeg():
                self.set_start_button_state_thread_safe("normal")
                return

            input_path = self.input_file.get()
            filename, ext = os.path.splitext(input_path)
            output_path = f"{filename}_upscaled.mp4"

            res = self.resolution_var.get().split("x")
            width, height = res[0], res[1]
            preset = self.preset_var.get()

            # Note: FFmpeg scale_cuda with interp_algo=superres does not support `param`.
            # RTX VSR quality level is typically managed by the driver/NVIDIA Control Panel.
            # We simply use `scale_cuda=w=X:h=Y:interp_algo=superres`.

            ffmpeg_cmd = "ffmpeg.exe" if os.name == "nt" else "ffmpeg"
            if not shutil.which(ffmpeg_cmd) and os.path.exists(ffmpeg_cmd):
                ffmpeg_cmd = f"./{ffmpeg_cmd}" # Ensure we use local if not in PATH on linux/mac test

            cmd = [
                ffmpeg_cmd,
                "-y", # Overwrite output
                "-hwaccel", "cuda",
                "-hwaccel_output_format", "cuda",
                "-i", input_path,
                "-vf", f"scale_cuda=w={width}:h={height}:interp_algo=superres",
                "-c:v", "hevc_nvenc", # Use HEVC (H.265) for better quality/size, or h264_nvenc
                "-preset", preset,
                "-c:a", "copy", # Audio passthrough
                output_path
            ]

            self.log_thread_safe(f"[Info] Running Command: {' '.join(cmd)}")

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )

            for line in process.stdout:
                if "frame=" in line or "size=" in line or "time=" in line:
                    pass
                else:
                    self.log_thread_safe(line.strip())

            process.wait()

            if process.returncode == 0:
                self.log_thread_safe(f"[Success] Upscaling completed!\nOutput saved to: {output_path}")
            else:
                self.log_thread_safe(f"[Error] FFmpeg exited with code {process.returncode}")

        except Exception as e:
            self.log_thread_safe(f"[Exception] {str(e)}")
            self.log_thread_safe(traceback.format_exc())
        finally:
            self.set_start_button_state_thread_safe("normal")

if __name__ == "__main__":
    app = App()
    app.mainloop()
