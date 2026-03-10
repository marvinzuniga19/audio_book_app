# Audiobook App

Aplicación de escritorio para convertir archivos de texto y PDF a audio usando síntesis de voz.

## Características

- Lee archivos **PDF** y **TXT**
- Usa voces en español de Microsoft Edge TTS
- Controles de reproducción: Play, Pausa, Reanudar, Detener
- Ajuste de velocidad y volumen
- Atajos de teclado: Espacio (play/pausa), S (detener)
- Tema claro/oscuro

## Requisitos

```
pip install -r requirements.txt
```

También necesitas:
- `ffmpeg` (para conversión de audio)
- `aplay` (para reproducir audio en Linux)

## Uso

```bash
python main.py
```

1. Haz clic en "Examinar" para seleccionar un archivo PDF o TXT
2. Selecciona una voz del menú desplegable
3. Ajusta la velocidad y volumen con los controles deslizantes
4. Presiona "▶ Reproducir" o Espacio para comenzar

## Atajos de teclado

| Tecla | Acción |
|-------|--------|
| Espacio | Play / Pausa |
| S | Detener |

## Dependencias

- customtkinter - Interfaz gráfica moderna
- edge-tts - Síntesis de voz
- simpleaudio - Reproducción de audio
- PyPDF2 - Lectura de PDFs
