# controls.py
import asyncio
import os
import subprocess
import threading
import time
import tempfile
from voice_settings import generate_audio_async


class AudioController:
    def __init__(
        self, lines, voice_name, rate, volume, on_finish_callback, on_line_callback=None
    ):
        self.lines = lines
        self.voice_name = voice_name
        self.rate = rate
        self.volume = volume
        self.on_finish_callback = on_finish_callback
        self.on_line_callback = on_line_callback

        self.stop_event = threading.Event()
        self.pause_event = threading.Event()
        self.current_line_index = 0
        self.thread = None
        self.process = None
        self._line_buffer = []

    def start(self, start_index=0):
        self.current_line_index = start_index
        self.stop_event.clear()
        self.pause_event.clear()
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def pause(self):
        self.pause_event.set()
        if self.process:
            self.process.terminate()

    def resume(self):
        self.pause_event.clear()

    def stop(self):
        self.stop_event.set()
        self.pause_event.clear()
        if self.process:
            self.process.terminate()
        self.current_line_index = 0

    def is_playing(self):
        return (
            self.thread is not None
            and self.thread.is_alive()
            and not self.pause_event.is_set()
        )

    def is_paused(self):
        return self.pause_event.is_set()

    def get_current_index(self):
        return self.current_line_index

    def _run(self):
        rate_percent = f"+{int((self.rate - 200) / 2)}%"
        volume_percent = f"+{int((self.volume - 1.0) * 100)}%"

        for i in range(self.current_line_index, len(self.lines)):
            if self.stop_event.is_set():
                break

            while self.pause_event.is_set():
                if self.stop_event.is_set():
                    break
                time.sleep(0.1)
            if self.stop_event.is_set():
                break

            self.current_line_index = i
            line = self.lines[i].strip()
            if not line:
                continue

            if self.on_line_callback:
                self.on_line_callback(i, len(self.lines))

            try:
                with tempfile.NamedTemporaryFile(
                    delete=False, suffix=".mp3"
                ) as mp3_file:
                    mp3_path = mp3_file.name
                with tempfile.NamedTemporaryFile(
                    delete=False, suffix=".wav"
                ) as wav_file:
                    wav_path = wav_file.name

                asyncio.run(
                    generate_audio_async(
                        line, self.voice_name, mp3_path, rate_percent, volume_percent
                    )
                )

                subprocess.run(
                    ["ffmpeg", "-y", "-i", mp3_path, "-ar", "16000", wav_path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )

                self.process = subprocess.Popen(
                    ["aplay", "-q", wav_path],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                self.process.wait()

                os.remove(mp3_path)
                os.remove(wav_path)

            except Exception as e:
                print(f"Error reproduciendo: {e}")

        if self.on_finish_callback:
            self.on_finish_callback()
