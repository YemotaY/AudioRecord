#!/usr/bin/env python3

import os
import shutil
import tempfile
import threading
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox

class AudioRecorder:
    def __init__(self, root):
        self.root = root
        self.root.title("Audio Recorder")
        self.root.geometry("360x230")
        self.root.resizable(False, False)

        self.process = None
        self.recording = False
        self.countdown_active = False
        self.temp_file = None

        tk.Label(
            root,
            text="Audio Recorder",
            font=("sans-serif", 18, "bold")
        ).pack(pady=(20, 5))

        self.status = tk.StringVar(value="Ready")

        tk.Label(
            root,
            textvariable=self.status,
            font=("sans-serif", 11)
        ).pack(pady=10)

        self.record_button = tk.Button(
            root,
            text="●  Record",
            width=20,
            height=2,
            bg="#d9534f",
            fg="white",
            command=self.start_recording
        )
        self.record_button.pack(pady=5)

        self.stop_button = tk.Button(
            root,
            text="■  Stop",
            width=20,
            height=2,
            state=tk.DISABLED,
            command=self.stop_recording
        )
        self.stop_button.pack(pady=5)

        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def get_default_monitor(self):
        """Return the monitor source of the current default sink."""

        try:
            result = subprocess.run(
                ["pactl", "get-default-sink"],
                capture_output=True,
                text=True,
                check=True
            )

            sink = result.stdout.strip()

            if not sink:
                raise RuntimeError("No default audio sink found.")

            # PulseAudio/PipeWire monitor sources normally use:
            #
            #     <sink-name>.monitor
            #
            return f"{sink}.monitor"

        except FileNotFoundError:
            raise RuntimeError(
                "pactl was not found.\n\n"
                "Make sure pipewire-pulse is installed."
            )

        except subprocess.CalledProcessError as e:
            raise RuntimeError(
                f"Could not determine the default audio sink:\n{e.stderr}"
            )

    def start_recording(self):
        if self.recording or self.countdown_active:
            return

        try:
            monitor = self.get_default_monitor()
        except Exception as e:
            messagebox.showerror("Audio error", str(e))
            return

        self.monitor = monitor
        self.countdown_active = True

        self.record_button.config(state=tk.DISABLED)

        self.countdown(3)

    def countdown(self, seconds):
        if not self.countdown_active:
            return

        if seconds > 0:
            self.status.set(f"Starting in {seconds}...")
            self.root.after(
                1000,
                lambda: self.countdown(seconds - 1)
            )
        else:
            self.countdown_active = False
            self.recording = True

            self.status.set(
                f"Recording\n{self.monitor}"
            )

            self.stop_button.config(state=tk.NORMAL)

            threading.Thread(
                target=self.record_audio,
                daemon=True
            ).start()

    def record_audio(self):
        # Create a temporary WAV file.
        fd, self.temp_file = tempfile.mkstemp(
            suffix=".wav",
            prefix="audio_recorder_"
        )
        os.close(fd)

        command = [
            "ffmpeg",
            "-y",

            # PulseAudio/PipeWire input
            "-f", "pulse",

            # Default sink monitor
            "-i", self.monitor,

            # Stereo, 48 kHz
            "-ac", "2",
            "-ar", "48000",

            # Uncompressed PCM WAV
            "-c:a", "pcm_s16le",

            self.temp_file
        ]

        try:
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True
            )

            self.process.wait()

        except Exception as e:
            self.root.after(
                0,
                lambda: self.recording_failed(str(e))
            )

    def stop_recording(self):
        if not self.recording:
            return

        self.status.set("Stopping...")
        self.stop_button.config(state=tk.DISABLED)

        self.recording = False

        if self.process:
            try:
                # Ask FFmpeg to finish the WAV cleanly.
                self.process.communicate(
                    input="q\n",
                    timeout=5
                )
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait()

            self.process = None

        self.root.after(100, self.save_recording)

    def save_recording(self):
        if not self.temp_file or not os.path.exists(self.temp_file):
            self.status.set("No recording available.")
            self.record_button.config(state=tk.NORMAL)

            messagebox.showerror(
                "Recording error",
                "The recording file was not created."
            )
            return

        filename = filedialog.asksaveasfilename(
            title="Save recording",
            defaultextension=".wav",
            filetypes=[
                ("WAV audio", "*.wav"),
                ("All files", "*.*")
            ],
            initialfile="recording.wav"
        )

        if not filename:
            try:
                os.remove(self.temp_file)
            except OSError:
                pass

            self.status.set("Recording discarded.")
            self.record_button.config(state=tk.NORMAL)
            return

        try:
            # Fix | ERRNO 18 invalid cross-device link |
            shutil.copy2(self.temp_file, filename)
            os.remove(self.temp_file)

            self.status.set("Recording saved.")

            messagebox.showinfo(
                "Recording saved",
                f"Saved to:\n\n{filename}"
            )

        except Exception as e:
            messagebox.showerror(
                "Save error",
                str(e)
            )

        self.temp_file = None
        self.record_button.config(state=tk.NORMAL)

    def recording_failed(self, error):
        self.recording = False
        self.countdown_active = False

        if self.process:
            try:
                self.process.kill()
            except Exception:
                pass

            self.process = None

        self.stop_button.config(state=tk.DISABLED)
        self.record_button.config(state=tk.NORMAL)
        self.status.set("Recording failed.")

        messagebox.showerror(
            "Recording error",
            error
        )

    def close(self):
        if self.process:
            try:
                self.process.kill()
            except Exception:
                pass

        if self.temp_file and os.path.exists(self.temp_file):
            try:
                os.remove(self.temp_file)
            except OSError:
                pass

        self.root.destroy()


def main():
    root = tk.Tk()
    AudioRecorder(root)
    root.mainloop()


if __name__ == "__main__":
    main()
