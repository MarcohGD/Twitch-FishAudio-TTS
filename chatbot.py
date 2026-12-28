from twitchAPI.chat import Chat, ChatCommand, ChatEvent, EventData
from twitchAPI.twitch import Twitch
from twitchAPI.type import AuthScope
from twitchAPI.oauth import UserAuthenticator
from fishaudio import FishAudio
from fishaudio.utils import save
import numpy as np
import sounddevice as sd
import soundfile as sf
import re
import asyncio

# DOCUMENTACION DE UTILIDADES

# Fish Audio: https://docs.fish.audio/
# TwitchAPI (No TwitchIO): https://pytwitchapi.readthedocs.io/
# SoundDevice: https://python-sounddevice.readthedocs.io/

FISH_API_KEY = "tu_fishaudio_api_key" 

TTS_CMD = ["tts", "speak", "voz", "s", "t", "v"] # Todos los comandos posibles para usar

APP_ID = "tu_app_id" 
APP_SECRET = "tu_secret_id" # Cada uno se consiguen en https://dev.twitch.tv/console dentro de tu aplicacion.

SCOPES = [
    AuthScope.CHAT_READ, AuthScope.CHAT_EDIT # Permisos requeridos
]


CANAL = "tu_canal_de_twitch" # Nada más que decir


fishClient = FishAudio(api_key=FISH_API_KEY)

### Todas las voces disponibles, al ingresar el comando !tts -voz, la voz debe coincidir con el nombre del diccionario.
voces = {
    "miku": "ef1d3957caf2433db755f6cd9990e778",
    "teto": "0118a35dcb604837abe7961a43e13ba8",
    "yuri": "6f8616f79c0f4db9b367fdba0aba6b70",
    "mike": "010be4438a0f42de98224a3b9f2fcdbd",
    "rem": "a83eef9c3beb4447ac50b69027f7fe7c",
    "natsuki": "0f1de066bb6c4d03933aad3d0169cd0f",
    "goku": "484c23be0ce74f52bdec2f7821afea29",
    "madoka": "a00a2848fef646fdacfc21830af27d2c",
    "bocchi": "6eef1184091d4e96aceb90b4681a5400",
    "kita": "1dfe2a1c412b451d959638883ecc56b2",
    "cepillin": "9ad9d622ec0b4b32a973cf319a9d4782",
    "ñoño": "60ad6b19c7f74257b865fecca881dd56",
    "guitar": "cc9e393c5b154d05bfeb92d776ddbb32",
    "sayori": "53b1fdd08c714abda1a92947c68d7a0b",
    "homero": "134d19eda4c64cb0b2a84d93e327be3b",
    "tiktok": "a1fe2e1b6f324e27929d5088f2d09be3",
    "monika": "ebbf70c3f41b4ec39d723d3fb9b7af03",
    "vegetta": "6ea5e6f9499d4f15a47c88e13a93c17a",
    "nakano": "9ac3325ddbdb4fd6870d77342f473c90",
    "piccolo": "e6beb587d87b44268b04f6210c122604",
    "willyrex": "d7af80f36ae94b6382a8be6585500df8",
    "mitacap": "f6d09a07ba104c9eaa35e16666163f3a",
    "calamardo": "fe1ac2749cdf44da8bd8431f7ba0d140",
    "freezer": "a87e1a797bc2403493a75cbad65f8c9e",
    "homura": "d50bf59d84b04aa4b9f6bbe20cb5e695",
    "mrbeast": "22c38232afd146b78afdaed9d9799b53"
}

async def listaVoces(cmd: ChatCommand): # Respuesta en caso de que !tts este vacio
    stringVoces = ""
    listaV = [nombreVoz for nombreVoz in voces.keys()]
    listaV.sort(key=str.lower)
    for v in listaV:
        stringVoces += f" \"-{v}\""
    mensaje = f"Las voces disponibles son:{stringVoces} uwu."
    #print(mensaje)
    await enviarMsgTw(mensaje)

async def audioFish(mensaje, voz="default"):
    
    if voz.lower() in voces:
        character = voces[voz]

    audio = fishClient.tts.convert(
        text=mensaje,
        reference_id=character,
        model="s2.1-pro-free" # Cambiar el modelo de ser requerido
    )
    save(audio, "audio.mp3")

async def asyncPlayAudio():
    
    audio, freq = sf.read("audio.mp3")
    silencio = np.zeros(int(freq * 0.3), dtype=np.float32)
    audio = np.concatenate((audio, silencio)) # Se agrega silencio al final del audio
    sd.play(audio, samplerate=freq, latency="high")
    sd.wait()

async def enviarMsgTw(msg):
    await chat.send_message(text=msg, room=CANAL)
    

async def entroalcanal(ctx: EventData):
    await ctx.chat.join_room(CANAL)
    print('\n✅ El bot entró al canal con éxito ✅\n')


async def tts(ctx: ChatCommand): ## Logica cuando se usan los comandos de TTS_CMD
    mensaje = ctx.text

    #print(mensaje)
    # Esto detecta si el mensaje esta vacio
    for v in TTS_CMD:
        # Si lo está, manda el mensaje de ayuda
        if mensaje == f"!{v}":
            await enviarMsgTw("Usa TTS con !tts [-VOZ] mensaje, !voces muestra la lista de voces disponibles jeje.")
            return
        
        # Si no, elimina el pedazo de texto "!tts " o sus variantes alojadas en TTS_CMD
        mensaje = re.sub(f'!{v} ', '', mensaje)

    # Comienza la deteccion de personaje
    if "-" in mensaje.split(" ")[0]:
        voz = re.sub("-", "", mensaje.split(" ")[0])
        voz = voz.lower()
        mensaje = re.sub(f"-{voz} ", '', mensaje)
    else:
        voz = "tiktok"

    await audioFish(f"{mensaje}", voz=voz)
    await asyncPlayAudio()

async def runBot():

    global chat

    twitch = await Twitch(APP_ID, APP_SECRET)
    auth = UserAuthenticator(twitch, SCOPES)
    token, refresh_token = await auth.authenticate()
    await twitch.set_user_authentication(token, SCOPES, refresh_token)

    chat = await Chat(twitch)

    chat.register_event(ChatEvent.READY, entroalcanal)

    for c in TTS_CMD:
        chat.register_command(c, tts)
    chat.register_command("voces", listaVoces)

    chat.start()

    try:
        input('USA ENTER PARA SALIR\n')
    finally:
        chat.stop()
        await twitch.close()

asyncio.run(runBot())