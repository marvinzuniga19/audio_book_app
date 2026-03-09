# audiobook_app.py
import customtkinter as ctk
from constants import *
from file_handler import open_file_dialog, load_file
from voice_settings import get_available_voices, get_voice_display_name
from controls import AudioController


class AudiobookApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title(APP_TITLE)
        self.geometry(WINDOW_SIZE)

        self.file_path = ""
        self.lines = []
        self.audio_controller = None

        self.create_widgets()
        self.load_voices_into_combo()
        self.update_button_state()
        self.bind_shortcuts()

    def create_widgets(self):
        frame_file = ctk.CTkFrame(self)
        frame_file.pack(pady=10, padx=10, fill="x")

        self.label_file = ctk.CTkLabel(frame_file, text="Archivo:", font=("Arial", 14))
        self.label_file.pack(side="left", padx=5)

        self.entry_file = ctk.CTkEntry(frame_file, width=400)
        self.entry_file.pack(side="left", padx=5, expand=True, fill="x")

        self.btn_browse = ctk.CTkButton(
            frame_file, text="Examinar", command=self.browse_file, width=80
        )
        self.btn_browse.pack(side="left", padx=5)

        self.text_area = ctk.CTkTextbox(self, wrap="word", font=("Consolas", 12))
        self.text_area.pack(pady=10, padx=10, fill="both", expand=True)

        frame_controls = ctk.CTkFrame(self)
        frame_controls.pack(pady=5, padx=10, fill="x")

        self.btn_play = ctk.CTkButton(
            frame_controls, text="▶ Reproducir", command=self.play, width=100
        )
        self.btn_play.pack(side="left", padx=5)

        self.btn_pause = ctk.CTkButton(
            frame_controls,
            text="⏸ Pausar",
            command=self.pause,
            width=100,
            state="disabled",
        )
        self.btn_pause.pack(side="left", padx=5)

        self.btn_resume = ctk.CTkButton(
            frame_controls,
            text="⏵ Reanudar",
            command=self.resume,
            width=100,
            state="disabled",
        )
        self.btn_resume.pack(side="left", padx=5)

        self.btn_stop = ctk.CTkButton(
            frame_controls,
            text="⏹ Detener",
            command=self.stop,
            width=100,
            state="disabled",
        )
        self.btn_stop.pack(side="left", padx=5)

        self.btn_theme = ctk.CTkButton(
            frame_controls, text="🌙", command=self.toggle_theme, width=40
        )
        self.btn_theme.pack(side="right", padx=5)

        frame_settings = ctk.CTkFrame(self)
        frame_settings.pack(pady=10, padx=10, fill="x")

        self.label_voice = ctk.CTkLabel(frame_settings, text="Voz:")
        self.label_voice.grid(row=0, column=0, padx=5, pady=5, sticky="w")

        self.combo_voice = ctk.CTkComboBox(
            frame_settings, values=[], width=200, command=self.on_voice_change
        )
        self.combo_voice.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        self.label_voice_name = ctk.CTkLabel(
            frame_settings, text="", font=("Arial", 10, "italic")
        )
        self.label_voice_name.grid(row=0, column=2, padx=5, pady=5, sticky="w")

        self.label_rate = ctk.CTkLabel(frame_settings, text="Velocidad:")
        self.label_rate.grid(row=1, column=0, padx=5, pady=5, sticky="w")

        self.slider_rate = ctk.CTkSlider(
            frame_settings,
            from_=RATE_MIN,
            to=RATE_MAX,
            number_of_steps=250,
            command=self.on_rate_change,
        )
        self.slider_rate.set(DEFAULT_RATE)
        self.slider_rate.grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        self.rate_value = ctk.CTkLabel(frame_settings, text=str(DEFAULT_RATE))
        self.rate_value.grid(row=1, column=2, padx=5, pady=5)

        self.label_volume = ctk.CTkLabel(frame_settings, text="Volumen:")
        self.label_volume.grid(row=2, column=0, padx=5, pady=5, sticky="w")

        self.slider_volume = ctk.CTkSlider(
            frame_settings,
            from_=VOLUME_MIN,
            to=VOLUME_MAX,
            number_of_steps=100,
            command=self.on_volume_change,
        )
        self.slider_volume.set(DEFAULT_VOLUME)
        self.slider_volume.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        self.volume_value = ctk.CTkLabel(frame_settings, text=f"{DEFAULT_VOLUME:.2f}")
        self.volume_value.grid(row=2, column=2, padx=5, pady=5)

        frame_settings.columnconfigure(1, weight=1)

        self.progress_label = ctk.CTkLabel(self, text="", font=("Arial", 10))
        self.progress_label.pack(pady=(0, 5), padx=10)

        self.progress_bar = ctk.CTkProgressBar(self, width=600)
        self.progress_bar.pack(pady=(0, 10), padx=10)
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            self, text="Listo | Espacio: Play/Pausa | S: Detener", anchor="w"
        )
        self.status_label.pack(pady=5, padx=10, fill="x")

    def bind_shortcuts(self):
        self.bind("<space>", lambda e: self.toggle_play_pause())
        self.bind("s", lambda e: self.stop())
        self.bind("S", lambda e: self.stop())

    def toggle_play_pause(self):
        if self.audio_controller and self.audio_controller.is_playing():
            self.pause()
        elif self.audio_controller and self.audio_controller.is_paused():
            self.resume()
        else:
            self.play()

    def toggle_theme(self):
        current = ctk.get_appearance_mode()
        ctk.set_appearance_mode("light" if current == "dark" else "dark")

    def load_voices_into_combo(self):
        try:
            voices = get_available_voices()
            self.combo_voice.configure(values=voices)
            if voices:
                self.combo_voice.set(voices[0])
                self.on_voice_change(voices[0])
        except Exception as e:
            self.status_label.configure(text=f"Error cargando voces: {e}")

    def on_voice_change(self, voice):
        display_name = get_voice_display_name(voice)
        self.label_voice_name.configure(text=display_name)

    def browse_file(self):
        file_path = open_file_dialog()
        if file_path:
            self.file_path = file_path
            self.entry_file.delete(0, "end")
            self.entry_file.insert(0, file_path)
            self.load_file_content()

    def load_file_content(self):
        try:
            self.lines = load_file(self.file_path)
            self.text_area.delete("1.0", "end")
            self.text_area.insert("1.0", "".join(self.lines))
            self.status_label.configure(text=f"Archivo cargado: {self.file_path}")
            self.stop()
        except Exception as e:
            self.status_label.configure(text=f"Error al leer archivo: {e}")

    def play(self):
        if not self.lines:
            self.status_label.configure(text="Primero carga un archivo.")
            return

        if self.audio_controller and self.audio_controller.is_paused():
            self.resume()
            return

        voice = self.combo_voice.get()
        rate = int(self.slider_rate.get())
        volume = self.slider_volume.get()
        start_index = 0

        self.audio_controller = AudioController(
            lines=self.lines,
            voice_name=voice,
            rate=rate,
            volume=volume,
            on_finish_callback=self.on_playback_finished,
            on_line_callback=self.on_line_progress,
        )
        self.audio_controller.start(start_index)
        self.status_label.configure(text="Reproduciendo... (Espacio: pausar)")
        self.update_button_state()

    def pause(self):
        if self.audio_controller:
            self.audio_controller.pause()
            self.status_label.configure(text="Pausado")
            self.update_button_state()

    def resume(self):
        if self.audio_controller and self.audio_controller.is_paused():
            self.audio_controller.resume()
            self.status_label.configure(text="Reanudando...")
            self.update_button_state()

    def stop(self):
        if self.audio_controller:
            self.audio_controller.stop()
            self.audio_controller = None
        self.progress_bar.set(0)
        self.progress_label.configure(text="")
        self.status_label.configure(text="Detenido")
        self.update_button_state()

    def on_playback_finished(self):
        self.audio_controller = None
        self.progress_bar.set(0)
        self.progress_label.configure(text="")
        self.status_label.configure(text="Reproducción finalizada")
        self.update_button_state()

    def on_line_progress(self, current, total):
        if total > 0:
            progress = current / total
            self.progress_bar.set(progress)
            self.progress_label.configure(text=f"Línea {current + 1} de {total}")

    def on_rate_change(self, value):
        self.rate_value.configure(text=str(int(value)))

    def on_volume_change(self, value):
        self.volume_value.configure(text=f"{value:.2f}")

    def update_button_state(self):
        if self.audio_controller:
            if self.audio_controller.is_paused():
                self.btn_play.configure(state="disabled")
                self.btn_pause.configure(state="disabled")
                self.btn_resume.configure(state="normal")
                self.btn_stop.configure(state="normal")
            else:
                self.btn_play.configure(state="disabled")
                self.btn_pause.configure(state="normal")
                self.btn_resume.configure(state="disabled")
                self.btn_stop.configure(state="normal")
        else:
            self.btn_play.configure(state="normal")
            self.btn_pause.configure(state="disabled")
            self.btn_resume.configure(state="disabled")
            self.btn_stop.configure(state="disabled")
