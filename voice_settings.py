# voice_settings.py
import asyncio
import edge_tts

VOICES = [
    "es-ES-ElviraNeural",
    "es-ES-AlvaroNeural",
    "es-MX-DaliaNeural",
    "es-MX-JorgeNeural",
    "es-AR-TomasNeural",
    "es-CO-GonzaloNeural",
    "es-CL-CatalinaNeural",
]

VOICE_NAMES = {
    "es-ES-ElviraNeural": "Elvira (España)",
    "es-ES-AlvaroNeural": "Álvaro (España)",
    "es-MX-DaliaNeural": "Dalia (México)",
    "es-MX-JorgeNeural": "Jorge (México)",
    "es-AR-TomasNeural": "Tomás (Argentina)",
    "es-CO-GonzaloNeural": "Gonzalo (Colombia)",
    "es-CL-CatalinaNeural": "Catalina (Chile)",
}


async def get_voices_async():
    voices = await edge_tts.list_voices()
    spanish_voices = [v["ShortName"] for v in voices if v["Locale"].startswith("es")]
    return spanish_voices if spanish_voices else VOICES


def get_available_voices():
    try:
        return asyncio.run(get_voices_async())
    except Exception:
        return VOICES


def get_voice_display_name(voice_id):
    return VOICE_NAMES.get(voice_id, voice_id)


async def generate_audio_async(text, voice, output_file, rate="+0%", volume="+0%"):
    communicate = edge_tts.Communicate(text, voice, rate=rate, volume=volume)
    await communicate.save(output_file)
