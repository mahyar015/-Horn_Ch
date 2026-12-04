
# ba_meta require api 9
# ba_meta export babase.Plugin

from babase import Plugin
import bauiv1 as bui
import bascenev1 as bs
import hashlib

ENABLED = True

PERSIAN = "اآبپتثجچحخدذرزژسشصضطظعغفقکگلمنوهی"
ENCRYPT = [
    "∆", "∇", "⊕", "⊗", "⊙", "⊛", "⊞", "⊟",
    "⊠", "⊡", "⌘", "⌥", "⌗", "⌖", "⌬", "⌭",
    "⌮", "⌯", "⌰", "⌱", "⌲", "⌳", "⌴", "⌵",
    "⌶", "⌷", "⌸", "⌹", "⌺", "⌻", "⌼", "⌽",
    "⌾", "⌿"
]

ENGLISH = "abcdefghijklmnopqrstuvwxyz"
ENCRYPT_EN = [
    "α", "β", "γ", "δ", "ε", "ζ", "η", "θ", "ι",
    "κ", "λ", "μ", "ν", "ξ", "ο", "π", "ρ", "σ",
    "τ", "υ", "φ", "χ", "ψ", "ω", "ϟ", "Ϟ"
]

PREFIX = "§SC§"

def encrypt(text):
    result = ""

    for char in text:
        if char in PERSIAN:
            index = PERSIAN.index(char)
            result += ENCRYPT[index]
        elif char.lower() in ENGLISH:
            index = ENGLISH.index(char.lower())
            result += ENCRYPT_EN[index]
        else:
            result += char

    return PREFIX + result


def decrypt(text):
    if not text.startswith(PREFIX):
        return text

    text = text[len(PREFIX):]
    result = ""

    for char in text:
        if char in ENCRYPT:
            result += PERSIAN[ENCRYPT.index(char)]
        elif char in ENCRYPT_EN:
            result += ENGLISH[ENCRYPT_EN.index(char)]
        else:
            result += char

    return result


class SecretChat(Plugin):

    def __init__(self):
        global ENABLED

        self.original_chat = bs.chatmessage
        bs.chatmessage = self.handle_chat

        bui.screenmessage(
            "Secret Chat Loaded",
            color=(0.3, 1.0, 0.5)
        )

        self.create_button()

    def handle_chat(self, msg, *args, **kwargs):
        try:
            if ENABLED:
                msg = encrypt(str(msg))

            return self.original_chat(msg, *args, **kwargs)

        except Exception as exc:
            print("[SECRET CHAT]", exc)
            return self.original_chat(msg, *args, **kwargs)

    def create_button(self):
        try:
            bui.containerwidget(
                edit=bui.get_special_widget('overlay_stack'),
                selected_child=None
            )
        except Exception:
            pass

        bui.screenmessage(
            "Secret Chat: ON",
            color=(0.3, 1.0, 0.5)
        )

    def toggle(self):
        global ENABLED

        ENABLED = not ENABLED

        state = "ON" if ENABLED else "OFF"

        bui.screenmessage(
            "Secret Chat: " + state,
            color=(0.3, 1.0, 0.5)
        )

    def on_app_running(self):
        pass
