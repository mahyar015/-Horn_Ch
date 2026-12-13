from babase import Plugin
from bauiv1 import (
    containerwidget as cw,
    buttonwidget as bw,
    textwidget as tw,
    get_special_widget as gsw,
    getsound as gs,
    apptimer as teck,
    UIScale as uis,
    app as APP,
    Call,
    clipboard_is_supported as CIS,
    scrollwidget as sw
)
from bascenev1 import (
    chatmessage as CM,
    screenmessage as push,
    get_chat_messages as GCM,
    get_game_roster as get_roster,
    connect_to_party as original_connect,
    disconnect_from_host as original_disconnect,
    get_connection_to_host_info_2 as get_connection_info
)
import math
import re
import time
import socket
import babase
import threading
import urllib.parse
import urllib.request
import json
import bauiv1 as bui
import bascenev1
from babase import app
from bascenev1lib.mainmenu import MainMenuSession

SIGNATURE = "By Mahyar"

DEFAULT_LIMITS = {
    'vip': 2000.0, 'cbb': 3000.0, 'cba': 50.0, 'h': 1.0,
    'pun': 1.0, 'sh': 1.0, 'sl': 2.0, 'fr': 2.0,
    'u': 0.5, 'sp': 50.0, 'z': 100.0, 'g': 100.0,
    'd': 1.0, 'cu': 3.0, 'k': 1000.0, 're': 200.0,
    'sm': 500.0, 'fly': 1.0, 'fl': 1.0, 'e': 10.0,
    'hug': 2.0, 'bot': 1.0, 'spin': 1000.0, 'fire': 50.0,
    'efs': 1.0, 'spike': 10.0, 'spidy': 100.0, 'rich': 20.0,
    'fish': 100.0, 'sol': 10.0, 'plasma': 500.0, 'hat': 50.0,
    'tag': 20.0, 'sig': 1000.0,
}

DEFAULT_REACTIONS = {'fr': 'u', 'cu': 'h', 'fl': 'fl'}
DEFAULT_COOLDOWNS = {'fr': 5.0, 'cu': 5.0, 'fl': 5.0}
DEFAULT_COOLDOWN = 5.0
DEFAULT_AUTO_REPLIES = {}


def get_limits():
    try:
        saved = app.config.get('mahyar_limits', None)
        if saved:
            d = dict(DEFAULT_LIMITS); d.update(saved); return d
    except: pass
    return dict(DEFAULT_LIMITS)


def save_limits(limits):
    try:
        app.config['mahyar_limits'] = dict(limits); app.config.commit()
    except: pass


def get_reactions():
    try:
        saved = app.config.get('mahyar_reactions_v18', None)
        if saved:
            d = dict(DEFAULT_REACTIONS); d.update(saved); return d
    except: pass
    return dict(DEFAULT_REACTIONS)


def save_reactions(reactions):
    try:
        app.config['mahyar_reactions_v18'] = dict(reactions); app.config.commit()
    except: pass


def get_cooldowns():
    try:
        saved = app.config.get('mahyar_cooldowns_v18', None)
        if saved:
            d = dict(DEFAULT_COOLDOWNS); d.update(saved); return d
    except: pass
    return dict(DEFAULT_COOLDOWNS)


def save_cooldowns(cooldowns):
    try:
        app.config['mahyar_cooldowns_v18'] = dict(cooldowns); app.config.commit()
    except: pass


def get_auto_replies():
    try:
        saved = app.config.get('mahyar_auto_replies', None)
        if saved:
            d = dict(DEFAULT_AUTO_REPLIES); d.update(saved); return d
    except: pass
    return dict(DEFAULT_AUTO_REPLIES)


def save_auto_replies(replies):
    try:
        app.config['mahyar_auto_replies'] = dict(replies); app.config.commit()
    except: pass


def get_spam_settings():
    try:
        msg = app.config.get('mahyar_spam_msg', '')
        delay = app.config.get('mahyar_spam_delay', 2.0)
        return msg, float(delay)
    except: return '', 2.0


def save_spam_settings(msg, delay):
    try:
        app.config['mahyar_spam_msg'] = msg
        app.config['mahyar_spam_delay'] = float(delay)
        app.config.commit()
    except: pass


def get_enabled_state(key, default=True):
    try:
        return app.config.get(f'mahyar_enabled_{key}', default)
    except: return default


def save_enabled_state(key, value):
    try:
        app.config[f'mahyar_enabled_{key}'] = value
        app.config.commit()
    except: pass


def get_saved_server():
    try:
        ip = app.config.get('mahyar_server_ip', '127.0.0.1')
        port = app.config.get('mahyar_server_port', 43210)
        return ip, int(port)
    except:
        return "127.0.0.1", 43210


def save_server(ip, port):
    try:
        app.config['mahyar_server_ip'] = ip
        app.config['mahyar_server_port'] = int(port)
        app.config.commit()
    except: pass


def get_mods_button_position(default_x=None, default_y=None):
    try:
        x = app.config.get('mahyar_mods_btn_x', default_x)
        y = app.config.get('mahyar_mods_btn_y', default_y)
        return float(x), float(y)
    except:
        return default_x, default_y


def save_mods_button_position(x, y):
    try:
        app.config['mahyar_mods_btn_x'] = float(x)
        app.config['mahyar_mods_btn_y'] = float(y)
        app.config.commit()
    except:
        pass


def get_filter_words():
    try:
        return list(app.config.get('mahyar_filter_words', []))
    except:
        return []


def save_filter_words(words):
    try:
        app.config['mahyar_filter_words'] = list(words)
        app.config.commit()
    except:
        pass


def get_filter_reply():
    try:
        return app.config.get('mahyar_filter_reply', 'u')
    except:
        return 'u'


def save_filter_reply(value):
    try:
        app.config['mahyar_filter_reply'] = str(value)
        app.config.commit()
    except:
        pass


def get_radar_players():
    """Return saved radar players keyed by their stable account id."""
    try:
        saved = app.config.get('mahyar_radar_players', {})
        return dict(saved) if isinstance(saved, dict) else {}
    except Exception:
        return {}


def save_radar_players(players):
    try:
        app.config['mahyar_radar_players'] = dict(players)
        app.config.commit()
    except Exception as exc:
        print(f"Radar save error: {exc}")


def get_radar_enabled():
    try:
        return bool(app.config.get('mahyar_radar_enabled', True))
    except Exception:
        return True


def save_radar_enabled(value):
    try:
        app.config['mahyar_radar_enabled'] = bool(value)
        app.config.commit()
    except Exception:
        pass


def _roster_account_id(entry):
    """Return a stable account identifier when the host exposes one."""
    if not isinstance(entry, dict):
        return None
    candidates = [entry.get(key) for key in
                  ('account_id', 'accountID', 'accountId', 'account')]
    for player in entry.get('players', []) or []:
        if isinstance(player, dict):
            candidates.extend(player.get(key) for key in
                              ('account_id', 'accountID', 'accountId', 'account'))
    for value in candidates:
        if isinstance(value, str) and value.strip():
            return value.strip()
        if isinstance(value, int) and value > 0:
            return str(value)
        if isinstance(value, dict):
            for key in ('id', 'account_id', 'accountID'):
                nested = value.get(key)
                if nested is not None and str(nested).strip():
                    return str(nested).strip()
    return None


def _roster_client_id(entry):
    if not isinstance(entry, dict):
        return None
    value = entry.get('client_id', entry.get('clientID', entry.get('clientid')))
    try:
        value = int(value)
        return value if value >= 0 else None
    except Exception:
        return None


def _roster_player_name(entry):
    if not isinstance(entry, dict):
        return 'Unknown'
    display = entry.get('display_string') or entry.get('displayString')
    if display:
        return str(display)
    names = []
    for player in entry.get('players', []) or []:
        if not isinstance(player, dict):
            continue
        name = (player.get('name_full') or player.get('nameFull') or
                player.get('name') or player.get('name_full_raw'))
        if name:
            names.append(str(name))
    return ', '.join(names) if names else 'Unknown'


auto_react_enabled = get_enabled_state('react', True)
auto_reply_enabled = get_enabled_state('reply', True)
auto_buyer_enabled = get_enabled_state('buyer', True)
filter_enabled = get_enabled_state('filter', True)

processed_sell_ids = set()
processed_buy_ids = set()
react_cooldown = {}
auto_reply_cooldown = {}
filter_cooldown = {}

spam_active = False
spam_message = ""
spam_delay = 2.0
spam_counter = 0
spam_timer = None

server_ip, server_port = get_saved_server()

auto_reconnect_enabled = False
auto_reconnect_busy = False

my_own_name = None
my_own_display_name = None
my_own_client_id = None
my_own_display_num = None
radar_seen_account_ids = set()
radar_enabled = get_radar_enabled()

# Chat translator: only the local PartyWindow display is translated.
chat_translate_enabled = bool(app.config.get('mahyar_chat_translate_enabled', False))
_translation_cache = {}
_translation_lock = threading.Lock()
_party_chat_original = None
_party_chat_hook_installed = False


def save_chat_translate_enabled(value):
    global chat_translate_enabled
    chat_translate_enabled = bool(value)
    try:
        app.config['mahyar_chat_translate_enabled'] = chat_translate_enabled
        app.config.commit()
    except Exception as exc:
        print(f'Chat translator setting error: {exc}')


def translate_text_to_persian(text):
    text = str(text).strip()
    if not text:
        return text
    with _translation_lock:
        cached = _translation_cache.get(text)
    if cached:
        return cached
    query = urllib.parse.urlencode({
        'client': 'gtx', 'sl': 'auto', 'tl': 'fa', 'dt': 't', 'q': text
    })
    request = urllib.request.Request(
        'https://translate.googleapis.com/translate_a/single?' + query,
        headers={'User-Agent': 'Mozilla/5.0'}
    )
    with urllib.request.urlopen(request, timeout=8) as response:
        data = json.loads(response.read().decode('utf-8'))
    translated = ''.join(
        str(part[0]) for part in (data[0] or [])
        if isinstance(part, list) and part and part[0]
    ).strip()
    if not translated:
        raise ValueError('Translator returned empty text')
    with _translation_lock:
        _translation_cache[text] = translated
        if len(_translation_cache) > 300:
            _translation_cache.pop(next(iter(_translation_cache)))
    return translated


def _translate_chat_message_async(window, message, original_handler):
    raw = str(message)
    if ': ' in raw:
        sender, body = raw.split(': ', 1)
        prefix = sender + ': '
    else:
        prefix, body = '', raw
    # Leave messages without Latin characters unchanged.
    if not re.search(r'[A-Za-z]', body):
        original_handler(window, raw)
        return

    def worker():
        try:
            translated = translate_text_to_persian(body)
            result = prefix + translated
        except Exception as exc:
            print(f'Chat translation failed: {exc}')
            result = prefix + '[ترجمه در دسترس نیست]'
        try:
            babase.pushcall(
                lambda: _deliver_translated_message(window, result, original_handler),
                from_other_thread=True
            )
        except Exception as exc:
            print(f'Chat translation callback failed: {exc}')

    threading.Thread(target=worker, daemon=True).start()


def _deliver_translated_message(window, message, original_handler):
    try:
        root = getattr(window, '_root_widget', None)
        if root is not None and root.exists():
            original_handler(window, message)
    except Exception as exc:
        print(f'Chat display error: {exc}')


def install_chat_translator_hook(party_module):
    global _party_chat_original, _party_chat_hook_installed
    if _party_chat_hook_installed:
        return
    original = party_module.PartyWindow.on_chat_message
    _party_chat_original = original

    def translated_on_chat_message(self, message):
        if not chat_translate_enabled:
            return original(self, message)
        if bool(app.config.get('Chat Muted', False)):
            return original(self, message)
        _translate_chat_message_async(self, message, original)

    party_module.PartyWindow.on_chat_message = translated_on_chat_message
    _party_chat_hook_installed = True


class ChatTranslatorWindow:
    def __init__(self, source):
        self.w = AR.cw(source=source, size=(300, 205), ps=AR.UIS() * 0.3)
        AR.add_close_button(self.w, position=(270, 170))
        tw(parent=self.w, text='Chat Translator', scale=0.9,
           position=(150, 165), h_align='center', color=(0, 1, 1))
        tw(parent=self.w, text='Translate English / Finglish to Persian',
           scale=0.48, position=(150, 130), h_align='center', color=(0.9, 0.9, 1))
        tw(parent=self.w, text='Only changes chat display on this device.',
           scale=0.43, position=(150, 108), h_align='center', color=(0.8, 0.8, 0.8))
        self.status = tw(parent=self.w,
            text='Status: ON' if chat_translate_enabled else 'Status: OFF',
            scale=0.7, position=(150, 75), h_align='center',
            color=(0, 1, 0) if chat_translate_enabled else (1, 0.5, 0))
        self.toggle_btn = bw(parent=self.w,
            label='Turn OFF' if chat_translate_enabled else 'Turn ON',
            size=(180, 32), position=(60, 25), on_activate_call=Call(self.toggle),
            color=(0.7, 0.2, 0.2) if chat_translate_enabled else (0.2, 0.65, 0.25),
            textcolor=(1, 1, 1), button_type='square', text_scale=0.7)

    def toggle(self):
        save_chat_translate_enabled(not chat_translate_enabled)
        enabled = chat_translate_enabled
        tw(self.status, text='Status: ON' if enabled else 'Status: OFF',
           color=(0, 1, 0) if enabled else (1, 0.5, 0))
        bw(self.toggle_btn, label='Turn OFF' if enabled else 'Turn ON',
           color=(0.7, 0.2, 0.2) if enabled else (0.2, 0.65, 0.25))
        bui.screenmessage('Chat Translator ON' if enabled else 'Chat Translator OFF',
                          color=(0, 1, 0) if enabled else (1, 0.5, 0))
        gs('dingSmall').play()

_limits_cache = None
_limits_cache_time = 0


def _get_cached_limits():
    global _limits_cache, _limits_cache_time
    now = time.time()
    if _limits_cache is None or (now - _limits_cache_time) > 2:
        try:
            _limits_cache = get_limits()
            _limits_cache_time = now
        except:
            return get_limits()
    return _limits_cache


class AR:
    @classmethod
    def UIS(c=0):
        i = APP.ui_v1.uiscale
        return [1.5, 1.1, 0.8][0 if i == uis.SMALL else 1 if i == uis.MEDIUM else 2]

    @classmethod
    def add_close_button(c, window, position=(10, 10)):
        return bw(
            parent=window, size=(24, 24), position=position, label='X',
            color=(0.6, 0.15, 0.25), textcolor=(1, 1, 1),
            on_activate_call=Call(c.swish, t=window)
        )

    @classmethod
    def bw(c, **k):
        return bw(**k, textcolor=(1, 1, 1), enable_sound=False, button_type='square')

    @classmethod
    def cw(c, source, ps=0, **k):
        o = source.get_screen_space_center() if source else None
        r = cw(
            **k, scale=c.UIS() + ps, transition='in_scale',
            color=(0.12, 0.14, 0.2), parent=gsw('overlay_stack'),
            scale_origin_stack_offset=o
        )
        cw(r, on_outside_click_call=Call(c.swish, t=r))
        return r

    swish = lambda c=0, t=0: (gs('swish').play(), cw(t, transition='out_scale') if t else t)
    err = lambda t: (gs('block').play(), push(t, color=(1, 1, 0)))


def get_my_ids():
    global my_own_client_id, my_own_display_num, my_own_name
    global my_own_display_name
    try:
        roster = get_roster()
        if not my_own_name:
            return None, None
        for entry in roster:
            display = str(entry.get('display_string', '') or '')
            if display.endswith(my_own_name):
                my_own_client_id = entry.get('client_id')
                my_own_display_name = display
                players = entry.get('players', [])
                if players:
                    name_full = players[0].get('name_full', '')
                    if name_full and ' ' in name_full:
                        try:
                            my_own_display_num = int(name_full.split(' ')[0])
                        except Exception:
                            my_own_display_num = None
                return my_own_client_id, my_own_display_num
        return None, None
    except Exception as e:
        print(f"Error getting IDs: {e}")
        return None, None


def is_own_chat_message(message):
    """True only when a chat line is explicitly attributed to this account."""
    global my_own_name, my_own_display_name
    try:
        if ': ' not in message:
            return False
        sender = message.split(': ', 1)[0].strip().casefold()
        if not sender:
            return False
        if not my_own_display_name:
            get_my_ids()
        accepted = {str(x).strip().casefold() for x in
                    (my_own_name, my_own_display_name) if x}
        return sender in accepted
    except Exception:
        return False



def safe_chat_send(message):
    try:
        CM(str(message))
        return True
    except Exception as e:
        print(f"Chat send error: {e}")
        return False


original_connect_to_party = original_connect

def new_connect_to_party(address, port=43210, print_progress=False):
    global server_ip, server_port
    server_ip = address
    server_port = port
    save_server(address, port)
    push(f'Saved server: {address}:{port}', color=(0, 1, 1))
    return original_connect_to_party(address, port, print_progress)


bascenev1.connect_to_party = new_connect_to_party


def check_auto_reply(msg):
    if not auto_reply_enabled: return False
    try:
        sender = None; content = msg
        if ': ' in msg:
            parts = msg.split(': ', 1)
            sender = parts[0].strip(); content = parts[1].strip()
        if not is_own_chat_message(msg):
            return False

        content_stripped = content.strip().casefold()

        for keyword, response in get_auto_replies().items():
            kw_lower = keyword.lower().strip()

            if content_stripped == kw_lower:
                cd_key = f"{keyword}_{sender or 'unknown'}"
                current_time = time.time()
                last_time = auto_reply_cooldown.get(cd_key, 0)
                if current_time - last_time < 2.0: continue
                auto_reply_cooldown[cd_key] = current_time
                if len(auto_reply_cooldown) > 50:
                    now = time.time()
                    to_del = [k for k, v in auto_reply_cooldown.items() if now - v > 60]
                    for k in to_del: del auto_reply_cooldown[k]
                safe_chat_send(response)
                try: gs('dingSmall').play()
                except: pass
                return True
    except Exception as e:
        print(f"Auto-Reply error: {e}")
    return False


def check_filter(msg):
    if not filter_enabled: return False
    try:
        sender = None; content = msg
        if ': ' in msg:
            parts = msg.split(': ', 1)
            sender = parts[0].strip(); content = parts[1].strip()

        if sender and my_own_name and sender == my_own_name:
            return False

        words = get_filter_words()
        if not words:
            return False

        content_lower = content.lower()
        for word in words:
            if word and word in content_lower:
                reply = get_filter_reply()
                cd_key = f"filter_{sender or 'unknown'}"
                current_time = time.time()
                last_time = filter_cooldown.get(cd_key, 0)
                if current_time - last_time < 2.0:
                    continue
                filter_cooldown[cd_key] = current_time
                if len(filter_cooldown) > 50:
                    now = time.time()
                    to_del = [k for k, v in filter_cooldown.items() if now - v > 60]
                    for k in to_del: del filter_cooldown[k]
                safe_chat_send(reply)
                try: gs('dingSmall').play()
                except: pass
                return True
    except Exception as e:
        print(f"Filter error: {e}")
    return False


INVISIBLE_CHARS = ['', '\u200b', '\u200c', '\u200d', '\u2060', '\u180e', '\ufeff', '\u200e', '\u200f', '\u2061']


def spam_send():
    global spam_active, spam_message, spam_delay, spam_timer, spam_counter
    if not spam_active: return
    try:
        suffix = INVISIBLE_CHARS[spam_counter % len(INVISIBLE_CHARS)]
        spam_counter += 1
        if spam_counter >= 100: spam_counter = 0
        safe_chat_send(spam_message + suffix)
        spam_timer = teck(spam_delay, spam_send)
    except:
        spam_active = False


def start_spam(message, delay=2.0):
    global spam_active, spam_message, spam_delay, spam_counter
    if spam_active: return
    spam_active = True
    spam_message = message
    spam_delay = float(delay)
    spam_counter = 0
    save_spam_settings(message, delay)
    spam_send()
    push(f"Spam Started: {message}", color=(0, 1, 0))


def stop_spam():
    global spam_active, spam_timer
    if spam_timer:
        try: spam_timer.cancel()
        except: pass
        spam_timer = None
    spam_active = False
    push("Spam Stopped", color=(1, 0.5, 0))


class Calculator:
    def __init__(s, source):
        s.w = AR.cw(source=source, size=(260, 350), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(235, 320))
        tw(parent=s.w, text='Math Engine', scale=0.8, position=(130, 315), h_align='center', color=(1, 0.5, 0.9))
        s.display = tw(parent=s.w, text='0', scale=1.0, position=(130, 275), h_align='center', color=(0.3, 1, 0.7), maxwidth=230)
        s.expression = tw(parent=s.w, text='', scale=0.45, position=(130, 255), h_align='center', color=(0.9, 0.7, 1), maxwidth=230)
        s.current_input = '0'
        s.previous_input = ''
        s.operation = None
        s.reset_next_input = False
        s.last_expression = ''
        bw(parent=s.w, label='Copy', size=(110, 22), position=(15, 225), on_activate_call=Call(s.copy_result), color=(0.4, 0.3, 0.7), textcolor=(1, 1, 1), button_type='square', text_scale=0.6)
        bw(parent=s.w, label='Send', size=(110, 22), position=(135, 225), on_activate_call=Call(s.send_to_chat), color=(0.7, 0.4, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.6)
        row_y = 195
        row_gap = 27
        btn_h = 22
        rows = [
            [('AC', s.clear_all, (15, row_y), (35, btn_h), (0.7, 0.2, 0.3)), ('+/-', s.toggle_sign, (55, row_y), (35, btn_h), (0.3, 0.4, 0.7)), ('%', s.percentage, (95, row_y), (35, btn_h), (0.3, 0.4, 0.7)), ('R', s.square_root, (135, row_y), (35, btn_h), (0.3, 0.4, 0.7)), ('x2', s.square, (175, row_y), (35, btn_h), (0.3, 0.4, 0.7)), ('÷', lambda: s.set_operation('/'), (215, row_y), (30, btn_h), (0.8, 0.6, 0.1))],
            [('7', lambda: s.append_number('7'), (15, row_y-row_gap), (35, btn_h), (0.25, 0.3, 0.45)), ('8', lambda: s.append_number('8'), (55, row_y-row_gap), (35, btn_h), (0.25, 0.3, 0.45)), ('9', lambda: s.append_number('9'), (95, row_y-row_gap), (35, btn_h), (0.25, 0.3, 0.45)), ('×', lambda: s.set_operation('*'), (135, row_y-row_gap), (35, btn_h), (0.8, 0.6, 0.1)), ('DEL', s.backspace, (175, row_y-row_gap), (35, btn_h), (0.6, 0.15, 0.25)), ('1/x', s.reciprocal, (215, row_y-row_gap), (30, btn_h), (0.3, 0.4, 0.7))],
            [('4', lambda: s.append_number('4'), (15, row_y-row_gap*2), (35, btn_h), (0.25, 0.3, 0.45)), ('5', lambda: s.append_number('5'), (55, row_y-row_gap*2), (35, btn_h), (0.25, 0.3, 0.45)), ('6', lambda: s.append_number('6'), (95, row_y-row_gap*2), (35, btn_h), (0.25, 0.3, 0.45)), ('-', lambda: s.set_operation('-'), (135, row_y-row_gap*2), (35, btn_h), (0.8, 0.6, 0.1)), ('n!', s.factorial, (175, row_y-row_gap*2), (35, btn_h), (0.3, 0.4, 0.7)), ('log', s.logarithm, (215, row_y-row_gap*2), (30, btn_h), (0.3, 0.4, 0.7))],
            [('1', lambda: s.append_number('1'), (15, row_y-row_gap*3), (35, btn_h), (0.25, 0.3, 0.45)), ('2', lambda: s.append_number('2'), (55, row_y-row_gap*3), (35, btn_h), (0.25, 0.3, 0.45)), ('3', lambda: s.append_number('3'), (95, row_y-row_gap*3), (35, btn_h), (0.25, 0.3, 0.45)), ('+', lambda: s.set_operation('+'), (135, row_y-row_gap*3), (35, btn_h), (0.8, 0.6, 0.1)), ('^', s.power, (175, row_y-row_gap*3), (35, btn_h), (0.3, 0.4, 0.7)), ('pi', s.pi_value, (215, row_y-row_gap*3), (30, btn_h), (0.5, 0.3, 0.7))],
            [('0', lambda: s.append_number('0'), (15, row_y-row_gap*4), (75, btn_h), (0.25, 0.3, 0.45)), ('.', s.add_decimal, (95, row_y-row_gap*4), (35, btn_h), (0.25, 0.3, 0.45)), ('=', s.calculate, (135, row_y-row_gap*4), (35, btn_h), (0.15, 0.65, 0.35)), ('e', s.e_value, (175, row_y-row_gap*4), (35, btn_h), (0.5, 0.3, 0.7)), ('!', s.factorial, (215, row_y-row_gap*4), (30, btn_h), (0.3, 0.4, 0.7))],
        ]
        for row in rows:
            for label, callback, pos, size, color in row:
                bw(parent=s.w, label=label, size=size, position=pos, on_activate_call=callback, color=color, textcolor=(1, 1, 1), button_type='square', text_scale=0.6)
        AR.swish()

    def append_number(s, number):
        if s.reset_next_input:
            s.current_input = '0'; s.reset_next_input = False
        current = s.current_input
        s.current_input = number if current == '0' else current + number
        s.update_display(); gs('click01').play()
    def add_decimal(s):
        if s.reset_next_input:
            s.current_input = '0'; s.reset_next_input = False
        current = s.current_input
        if '.' not in current:
            s.current_input = current + '.'; s.update_display(); gs('click01').play()
    def backspace(s):
        current = s.current_input
        if current != '0' and len(current) > 1: current = current[:-1]
        else: current = '0'
        s.current_input = current; s.update_display(); gs('swish').play()
    def update_display(s):
        try:
            if s.display.exists(): tw(s.display, text=s.current_input)
        except: pass
    def set_operation(s, op):
        if s.operation and not s.reset_next_input: s.calculate()
        s.previous_input = s.current_input; s.operation = op; s.reset_next_input = True
        op_symbol = {'+': '+', '-': '-', '*': '×', '/': '÷', '**': '^'}.get(op, op)
        try:
            if s.expression.exists(): tw(s.expression, text=f"{s.current_input} {op_symbol}")
        except: pass
        gs('click01').play()
    def calculate(s):
        try:
            if not s.operation or s.reset_next_input: return
            num1 = float(s.previous_input); num2 = float(s.current_input)
            op_symbol = {'+': '+', '-': '-', '*': '×', '/': '÷', '**': '^'}.get(s.operation, s.operation)
            s.last_expression = f"{s.previous_input} {op_symbol} {s.current_input}"
            if s.operation == '+': result = num1 + num2
            elif s.operation == '-': result = num1 - num2
            elif s.operation == '*': result = num1 * num2
            elif s.operation == '/':
                if num2 == 0: raise ZeroDivisionError
                result = num1 / num2
            elif s.operation == '**': result = num1 ** num2
            else: return
            result_str = str(int(result)) if result == int(result) else str(round(result, 10))
            s.current_input = result_str; s.last_expression += f" = {result_str}"
            try:
                if s.expression.exists(): tw(s.expression, text=s.last_expression)
            except: pass
            s.operation = None; s.reset_next_input = True; s.update_display(); gs('dingSmallHigh').play()
        except: s.current_input = 'Error'; s.update_display(); gs('error').play(); teck(2.0, s.clear_all)
    def clear_all(s):
        s.current_input = '0'; s.previous_input = ''; s.operation = None; s.reset_next_input = False; s.last_expression = ''
        s.update_display()
        try:
            if s.expression.exists(): tw(s.expression, text='')
        except: pass
        gs('swish').play()
    def toggle_sign(s):
        if s.current_input != '0':
            if s.current_input.startswith('-'): s.current_input = s.current_input[1:]
            else: s.current_input = '-' + s.current_input
            s.update_display(); gs('click01').play()
    def percentage(s):
        try: s.current_input = str(float(s.current_input) / 100); s.update_display(); gs('dingSmall').play()
        except: s.current_input = '0'; s.update_display()
    def square(s):
        try:
            v = float(s.current_input); result = v ** 2
            s.current_input = str(int(result)) if result == int(result) else str(round(result, 10))
            s.update_display(); gs('dingSmall').play()
        except: AR.err('Error!')
    def square_root(s):
        try:
            v = float(s.current_input)
            if v < 0: raise ValueError
            result = math.sqrt(v)
            s.current_input = str(int(result)) if result == int(result) else str(round(result, 10))
            s.update_display(); gs('dingSmall').play()
        except: AR.err('Error!')
    def reciprocal(s):
        try:
            v = float(s.current_input)
            if v == 0: raise ZeroDivisionError
            result = 1 / v
            s.current_input = str(int(result)) if result == int(result) else str(round(result, 10))
            s.update_display(); gs('dingSmall').play()
        except: AR.err('Error!')
    def factorial(s):
        try:
            v = int(float(s.current_input))
            if v < 0 or v > 170: raise ValueError
            result = math.factorial(v); s.current_input = str(result)
            s.update_display(); gs('dingSmall').play()
        except: AR.err('Error!')
    def logarithm(s):
        try:
            v = float(s.current_input)
            if v <= 0: raise ValueError
            result = math.log10(v); s.current_input = str(round(result, 6))
            s.update_display(); gs('dingSmall').play()
        except: AR.err('Error!')
    def power(s): s.set_operation('**')
    def pi_value(s):
        s.current_input = str(round(math.pi, 10)); s.reset_next_input = True
        s.update_display(); gs('dingSmall').play()
    def e_value(s):
        s.current_input = str(round(math.e, 10)); s.reset_next_input = True
        s.update_display(); gs('dingSmall').play()
    def copy_result(s):
        try:
            if CIS():
                from babase import clipboard_set_text
                text = s.last_expression if s.last_expression else s.current_input
                clipboard_set_text(text); bui.screenmessage(f'Copied: {text}', color=(0, 1, 0)); gs('dingSmall').play()
            else: AR.err('Clipboard not supported!')
        except Exception as e: AR.err(f'Copy error: {str(e)}')
    def send_to_chat(s):
        try:
            message = f"{s.last_expression}" if s.last_expression else f"{s.current_input}"
            safe_chat_send(message); bui.screenmessage(f'Sent: {message}', color=(0, 1, 0)); gs('dingSmall').play()
        except Exception as e: AR.err(f'Send error: {str(e)}')


class EditReactionWindow:
    def __init__(s, source, trigger_code, parent_window=None):
        s.trigger_code = trigger_code
        s.parent_window = parent_window
        s.w = AR.cw(source=source, size=(260, 200), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(230, 165))
        current = get_reactions().get(trigger_code, '')
        current_cd = get_cooldowns().get(trigger_code, DEFAULT_COOLDOWN)
        tw(parent=s.w, text=f'Edit "%{trigger_code}"', scale=0.75, position=(130, 160), h_align='center', color=(1, 1, 0))
        tw(parent=s.w, text='Reply with:', scale=0.5, position=(130, 140), h_align='center', color=(0.8, 0.8, 1))
        s.input = tw(parent=s.w, text=current, editable=True, scale=0.8, position=(25, 105), size=(210, 28), h_align='center', color=(0.9, 0.9, 0.9))
        tw(parent=s.w, text='Cooldown (sec):', scale=0.5, position=(130, 80), h_align='center', color=(0.8, 0.8, 1))
        s.cd_input = tw(parent=s.w, text=str(current_cd), editable=True, scale=0.8, position=(25, 50), size=(210, 28), h_align='center', color=(0.9, 0.9, 0.9))
        bw(parent=s.w, label='Save', size=(110, 28), position=(75, 10), on_activate_call=Call(s.save), color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        gs('swish').play()
    def save(s):
        value = tw(query=s.input).strip().lower()
        current_reactions = get_reactions()
        current_cooldowns = get_cooldowns()
        if value:
            current_reactions[s.trigger_code] = value
        else:
            if s.trigger_code in current_reactions: del current_reactions[s.trigger_code]
            if s.trigger_code in current_cooldowns: del current_cooldowns[s.trigger_code]
            save_reactions(current_reactions); save_cooldowns(current_cooldowns)
            bui.screenmessage(f'%{s.trigger_code} disabled', color=(1, 0.5, 0))
            gs('dingSmallHigh').play()
            if s.parent_window:
                try: s.parent_window.build_grid()
                except: pass
            AR.swish(s.w); return
        try: cd_value = float(tw(query=s.cd_input).strip())
        except: cd_value = DEFAULT_COOLDOWN
        if cd_value < 0: cd_value = 0
        current_reactions[s.trigger_code] = value
        current_cooldowns[s.trigger_code] = cd_value
        save_reactions(current_reactions); save_cooldowns(current_cooldowns)
        bui.screenmessage(f'%{s.trigger_code} -> {value}', color=(0, 1, 0))
        gs('dingSmallHigh').play()
        if s.parent_window:
            try: s.parent_window.build_grid()
            except: pass
        AR.swish(s.w)


class AddReactionWindow:
    def __init__(s, source, parent_window=None):
        s.parent_window = parent_window
        s.w = AR.cw(source=source, size=(260, 240), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(230, 205))
        tw(parent=s.w, text='Add New', scale=0.8, position=(130, 200), h_align='center', color=(1, 1, 0))
        tw(parent=s.w, text='When %:', scale=0.5, position=(130, 172), h_align='center', color=(1, 1, 1))
        s.trigger_input = tw(parent=s.w, text='', editable=True, scale=0.8, position=(25, 142), size=(210, 28), h_align='center', color=(0.9, 0.9, 0.9))
        tw(parent=s.w, text='Reply:', scale=0.5, position=(130, 115), h_align='center', color=(1, 1, 1))
        s.response_input = tw(parent=s.w, text='', editable=True, scale=0.8, position=(25, 85), size=(210, 28), h_align='center', color=(0.9, 0.9, 0.9))
        tw(parent=s.w, text='Cooldown (sec):', scale=0.5, position=(130, 58), h_align='center', color=(1, 1, 1))
        s.cd_input = tw(parent=s.w, text=str(DEFAULT_COOLDOWN), editable=True, scale=0.8, position=(25, 28), size=(210, 28), h_align='center', color=(0.9, 0.9, 0.9))
        bw(parent=s.w, label='Add', size=(120, 30), position=(70, -5), on_activate_call=Call(s.save), color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        gs('swish').play()
    def save(s):
        trigger = tw(query=s.trigger_input).strip().lower()
        response = tw(query=s.response_input).strip().lower()
        if not trigger or not response:
            AR.err('Both required!'); return
        try: cd_value = float(tw(query=s.cd_input).strip())
        except: cd_value = DEFAULT_COOLDOWN
        if cd_value < 0: cd_value = 0
        current_reactions = get_reactions()
        current_cooldowns = get_cooldowns()
        current_reactions[trigger] = response
        current_cooldowns[trigger] = cd_value
        save_reactions(current_reactions); save_cooldowns(current_cooldowns)
        bui.screenmessage(f'%{trigger} -> {response}', color=(0, 1, 0))
        gs('dingSmallHigh').play()
        if s.parent_window:
            try: s.parent_window.build_grid()
            except: pass
        AR.swish(s.w)


class ReactionEditorWindow:
    def __init__(s, source, parent_window=None):
        s.parent_window = parent_window
        s.w = AR.cw(source=source, size=(300, 380), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(270, 345))
        tw(parent=s.w, text='Auto React', scale=0.9, position=(150, 340), h_align='center', color=(0, 1, 1))
        s.id_text = tw(parent=s.w, text=f'cid={my_own_client_id or "?"} num={my_own_display_num if my_own_display_num is not None else "?"}', position=(150, 308), scale=0.35, h_align='center', color=(0, 1, 1))
        s.scroll = sw(parent=s.w, size=(260, 160), position=(20, 145))
        s.container = cw(parent=s.scroll, size=(240, 300), background=False)
        s.item_buttons = {}
        s.build_grid()
        bw(parent=s.w, label='+ Add', size=(75, 26), position=(20, 108), on_activate_call=Call(s.add_new), color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1), button_type='square', text_scale=0.55)
        bw(parent=s.w, label='Reset', size=(75, 26), position=(105, 108), on_activate_call=Call(s.reset_all), color=(0.7, 0.3, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.55)
        bw(parent=s.w, label='IDs', size=(75, 26), position=(190, 108), on_activate_call=Call(s.refresh_ids), color=(0.4, 0.3, 0.7), textcolor=(1, 1, 1), button_type='square', text_scale=0.55)
        s.toggle_btn = bw(parent=s.w, label='ON' if auto_react_enabled else 'OFF', size=(260, 28), position=(20, 72), on_activate_call=Call(s.toggle), color=(0.2, 0.7, 0.2) if auto_react_enabled else (0.7, 0.2, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        gs('swish').play()
    def build_grid(s):
        current_reactions = get_reactions()
        current_cooldowns = get_cooldowns()
        for child in s.container.get_children(): child.delete()
        s.item_buttons.clear()
        items = list(current_reactions.items())
        row_height = 30
        total_h = len(items) * row_height + 20
        for i, (trigger, response) in enumerate(items):
            y = total_h - (i + 1) * row_height
            cd = current_cooldowns.get(trigger, DEFAULT_COOLDOWN)
            btn = bw(parent=s.container, label=f'%{trigger} -> {response} ({cd}s)', size=(165, 24), position=(5, y), on_activate_call=Call(s.edit_item, trigger), color=(0.25, 0.4, 0.6), textcolor=(1, 1, 1), button_type='square', text_scale=0.45)
            s.item_buttons[trigger] = btn
            bw(parent=s.container, label='X', size=(25, 24), position=(175, y), on_activate_call=Call(s.delete_item, trigger), color=(0.7, 0.2, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.6)
        cw(s.container, size=(240, total_h))
    def refresh_ids(s):
        cid, num = get_my_ids()
        display_num = num if num is not None else "?"
        tw(s.id_text, text=f'cid={cid or "?"} num={display_num}', color=(0, 1, 0))
        bui.screenmessage(f'cid={cid}, num={display_num}', color=(0, 1, 0))
        gs('dingSmallHigh').play()
    def add_new(s): AddReactionWindow(s.w, parent_window=s)
    def edit_item(s, trigger): EditReactionWindow(s.w, trigger_code=trigger, parent_window=s)
    def delete_item(s, trigger):
        current_reactions = get_reactions()
        current_cooldowns = get_cooldowns()
        if trigger in current_reactions: del current_reactions[trigger]
        if trigger in current_cooldowns: del current_cooldowns[trigger]
        save_reactions(current_reactions); save_cooldowns(current_cooldowns)
        bui.screenmessage(f'Deleted: %{trigger}', color=(1, 0.5, 0)); gs('dingSmallLow').play()
        s.build_grid()
    def reset_all(s):
        save_reactions(dict(DEFAULT_REACTIONS))
        save_cooldowns(dict(DEFAULT_COOLDOWNS))
        bui.screenmessage('Reset!', color=(0, 1, 1)); gs('dingSmallHigh').play()
        s.build_grid()
    def toggle(s):
        global auto_react_enabled
        auto_react_enabled = not auto_react_enabled
        save_enabled_state('react', auto_react_enabled)
        if auto_react_enabled:
            bw(s.toggle_btn, label='ON', color=(0.2, 0.7, 0.2)); bui.screenmessage('React ON', color=(0, 1, 0))
        else:
            bw(s.toggle_btn, label='OFF', color=(0.7, 0.2, 0.2)); bui.screenmessage('React OFF', color=(1, 0.5, 0))
        gs('dingSmall').play()


class EditAutoReplyWindow:
    def __init__(s, source, keyword, parent_window=None):
        s.keyword = keyword; s.parent_window = parent_window
        s.w = AR.cw(source=source, size=(260, 180), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(230, 145))
        current = get_auto_replies().get(keyword, '')
        tw(parent=s.w, text=f'Edit "{keyword}"', scale=0.75, position=(130, 140), h_align='center', color=(1, 1, 0))
        tw(parent=s.w, text='Reply:', scale=0.5, position=(130, 118), h_align='center', color=(0.8, 0.8, 1))
        s.input = tw(parent=s.w, text=current, editable=True, scale=0.8, position=(25, 82), size=(210, 28), h_align='center', color=(0.9, 0.9, 0.9))
        bw(parent=s.w, label='Save', size=(80, 28), position=(35, 30), on_activate_call=Call(s.save), color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        bw(parent=s.w, label='Delete', size=(80, 28), position=(145, 30), on_activate_call=Call(s.delete), color=(0.7, 0.2, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        gs('swish').play()
    def save(s):
        value = tw(query=s.input).strip()
        if not value: AR.err('Required!'); return
        current = get_auto_replies()
        current[s.keyword] = value
        save_auto_replies(current)
        bui.screenmessage(f'Saved!', color=(0, 1, 0)); gs('dingSmallHigh').play()
        if s.parent_window:
            try: s.parent_window.build_grid()
            except: pass
        AR.swish(s.w)
    def delete(s):
        current = get_auto_replies()
        if s.keyword in current: del current[s.keyword]
        save_auto_replies(current)
        bui.screenmessage(f'Deleted!', color=(1, 0.5, 0)); gs('dingSmallLow').play()
        if s.parent_window:
            try: s.parent_window.build_grid()
            except: pass
        AR.swish(s.w)


class AddAutoReplyWindow:
    def __init__(s, source, parent_window=None):
        s.parent_window = parent_window
        s.w = AR.cw(source=source, size=(260, 210), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(230, 175))
        tw(parent=s.w, text='Add Auto Reply', scale=0.8, position=(130, 170), h_align='center', color=(1, 1, 0))
        tw(parent=s.w, text='Exact message:', scale=0.5, position=(130, 142), h_align='center', color=(1, 1, 1))
        s.keyword_input = tw(parent=s.w, text='', editable=True, scale=0.8, position=(25, 112), size=(210, 28), h_align='center', color=(0.9, 0.9, 0.9))
        tw(parent=s.w, text='Reply:', scale=0.5, position=(130, 85), h_align='center', color=(1, 1, 1))
        s.response_input = tw(parent=s.w, text='', editable=True, scale=0.8, position=(25, 55), size=(210, 28), h_align='center', color=(0.9, 0.9, 0.9))
        bw(parent=s.w, label='Add', size=(120, 30), position=(70, 10), on_activate_call=Call(s.save), color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        gs('swish').play()
    def save(s):
        keyword = tw(query=s.keyword_input).strip()
        response = tw(query=s.response_input).strip()
        if not keyword or not response: AR.err('Both required!'); return
        current = get_auto_replies()
        current[keyword] = response
        save_auto_replies(current)
        bui.screenmessage(f'Saved!', color=(0, 1, 0)); gs('dingSmallHigh').play()
        if s.parent_window:
            try: s.parent_window.build_grid()
            except: pass
        AR.swish(s.w)


class AutoReplyEditorWindow:
    def __init__(s, source, parent_window=None):
        s.parent_window = parent_window
        s.w = AR.cw(source=source, size=(300, 380), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(270, 345))
        tw(parent=s.w, text='Auto Reply', scale=0.9, position=(150, 340), h_align='center', color=(0, 1, 1))
        s.scroll = sw(parent=s.w, size=(260, 160), position=(20, 145))
        s.container = cw(parent=s.scroll, size=(240, 300), background=False)
        s.item_buttons = {}
        s.build_grid()
        bw(parent=s.w, label='+ Add', size=(75, 26), position=(20, 108), on_activate_call=Call(s.add_new), color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1), button_type='square', text_scale=0.55)
        bw(parent=s.w, label='Clear', size=(75, 26), position=(105, 108), on_activate_call=Call(s.clear_all), color=(0.7, 0.3, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.55)
        s.toggle_btn = bw(parent=s.w, label='ON' if auto_reply_enabled else 'OFF', size=(75, 26), position=(190, 108), on_activate_call=Call(s.toggle), color=(0.2, 0.7, 0.2) if auto_reply_enabled else (0.7, 0.2, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        gs('swish').play()
    def build_grid(s):
        current = get_auto_replies()
        for child in s.container.get_children(): child.delete()
        s.item_buttons.clear()
        items = list(current.items())
        row_height = 30
        total_h = len(items) * row_height + 20
        for i, (keyword, response) in enumerate(items):
            y = total_h - (i + 1) * row_height
            btn = bw(parent=s.container, label=f'{keyword} -> {response}', size=(165, 24), position=(5, y), on_activate_call=Call(s.edit_item, keyword), color=(0.25, 0.4, 0.6), textcolor=(1, 1, 1), button_type='square', text_scale=0.45)
            s.item_buttons[keyword] = btn
            bw(parent=s.container, label='X', size=(25, 24), position=(175, y), on_activate_call=Call(s.delete_item, keyword), color=(0.7, 0.2, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.6)
        cw(s.container, size=(240, total_h))
    def add_new(s): AddAutoReplyWindow(s.w, parent_window=s)
    def edit_item(s, keyword): EditAutoReplyWindow(s.w, keyword=keyword, parent_window=s)
    def delete_item(s, keyword):
        current = get_auto_replies()
        if keyword in current: del current[keyword]
        save_auto_replies(current)
        bui.screenmessage(f'Deleted!', color=(1, 0.5, 0)); gs('dingSmallLow').play()
        s.build_grid()
    def clear_all(s):
        save_auto_replies({})
        bui.screenmessage('Cleared!', color=(1, 0.5, 0)); gs('dingSmallLow').play()
        s.build_grid()
    def toggle(s):
        global auto_reply_enabled
        auto_reply_enabled = not auto_reply_enabled
        save_enabled_state('reply', auto_reply_enabled)
        if auto_reply_enabled:
            bw(s.toggle_btn, label='ON', color=(0.2, 0.7, 0.2)); bui.screenmessage('Reply ON', color=(0, 1, 0))
        else:
            bw(s.toggle_btn, label='OFF', color=(0.7, 0.2, 0.2)); bui.screenmessage('Reply OFF', color=(1, 0.5, 0))
        gs('dingSmall').play()


class SpamWindow:
    def __init__(s, source):
        saved_msg, saved_delay = get_spam_settings()
        s.w = AR.cw(source=source, size=(280, 250), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(255, 215))
        tw(parent=s.w, text='Spam', scale=0.9, position=(140, 210), h_align='center', color=(1, 0.5, 0.5))
        s.status = tw(parent=s.w, text='Not Spamming', position=(140, 175), h_align='center', scale=0.6, color=(1, 1, 0))
        tw(parent=s.w, text='Message:', scale=0.5, position=(140, 155), h_align='center', color=(1, 1, 1))
        s.msg_input = tw(parent=s.w, text=saved_msg, editable=True, scale=0.8, position=(25, 125), size=(230, 28), h_align='center', color=(0.9, 0.9, 0.9))
        tw(parent=s.w, text='Delay (seconds):', scale=0.5, position=(140, 100), h_align='center', color=(1, 1, 1))
        s.delay_input = tw(parent=s.w, text=str(saved_delay), editable=True, scale=0.8, position=(25, 70), size=(230, 28), h_align='center', color=(0.9, 0.9, 0.9))
        s.toggle_btn = bw(parent=s.w, label='START', size=(110, 28), position=(20, 35), on_activate_call=Call(s.start), color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        bw(parent=s.w, label='STOP', size=(110, 28), position=(150, 35), on_activate_call=Call(s.stop), color=(0.7, 0.2, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        gs('swish').play()
    def start(s):
        if spam_active: AR.err('Already!'); return
        msg = tw(query=s.msg_input).strip()
        if not msg: AR.err('Enter message!'); return
        try:
            delay = float(tw(query=s.delay_input).strip())
            if delay <= 0: raise ValueError
        except: AR.err('Invalid delay!'); return
        start_spam(msg, delay)
        tw(s.status, text=f'Spamming: {msg}', color=(0, 1, 0))
        bw(s.toggle_btn, label='ON', color=(0.2, 0.7, 0.2))
    def stop(s):
        stop_spam(); tw(s.status, text='Stopped', color=(1, 1, 0))
        bw(s.toggle_btn, label='START', color=(0.2, 0.7, 0.3))


class ReconnectWindow:
    def __init__(s, source):
        global server_ip, server_port
        server_ip, server_port = get_saved_server()

        s.w = AR.cw(source=source, size=(300, 270), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(270, 235))
        tw(parent=s.w, text='Server Manager', scale=0.9, position=(150, 230), h_align='center', color=(0, 1, 1))

        s.ip_text = tw(parent=s.w, text=f'IP: {server_ip}', position=(150, 195), h_align='center', scale=0.5, color=(0.8, 0.8, 1))
        s.port_text = tw(parent=s.w, text=f'Port: {server_port}', position=(150, 178), h_align='center', scale=0.5, color=(0.8, 0.8, 1))

        s.auto_btn = bw(parent=s.w, label='Auto Reconnect: ' + ('ON' if auto_reconnect_enabled else 'OFF'), size=(260, 32), position=(20, 138), on_activate_call=Call(s.toggle_auto), color=(0.2, 0.7, 0.2) if auto_reconnect_enabled else (0.7, 0.2, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.75)
        tw(parent=s.w, text='Auto rejoin if disconnected', position=(150, 118), scale=0.35, h_align='center', color=(0.7, 0.7, 1))

        tw(parent=s.w, text='Manual Connect:', scale=0.5, position=(150, 95), h_align='center', color=(1, 1, 1))
        s.ip_input = tw(parent=s.w, text=server_ip, editable=True, scale=0.7, position=(25, 68), size=(115, 24), h_align='center', color=(0.9, 0.9, 0.9))
        s.port_input = tw(parent=s.w, text=str(server_port), editable=True, scale=0.7, position=(160, 68), size=(115, 24), h_align='center', color=(0.9, 0.9, 0.9))

        bw(parent=s.w, label='Connect', size=(120, 28), position=(90, 30), on_activate_call=Call(s.manual_connect), color=(0.3, 0.5, 0.8), textcolor=(1, 1, 1), button_type='square', text_scale=0.6)
        bw(parent=s.w, label='Disconnect', size=(120, 28), position=(90, -3), on_activate_call=Call(s.disconnect), color=(0.7, 0.3, 0.3), textcolor=(1, 1, 1), button_type='square', text_scale=0.6)

        s.status = tw(parent=s.w, text='Ready', position=(150, 158), h_align='center', scale=0.45, color=(0.8, 0.8, 1))

        gs('swish').play()

    def disconnect(s):
        try:
            conn = get_connection_info()
            if conn:
                original_disconnect()
                bui.screenmessage('Disconnected', color=(1, 0.5, 0))
                tw(s.status, text='Disconnected', color=(1, 0.5, 0))
            else:
                AR.err('Not connected!')
        except Exception as e:
            AR.err(f'Failed: {e}')

    def manual_connect(s):
        global server_ip, server_port
        try:
            ip = tw(query=s.ip_input).strip()
            port = int(tw(query=s.port_input).strip())
            server_ip = ip
            server_port = port
            save_server(ip, port)
            tw(s.ip_text, text=f'IP: {server_ip}')
            tw(s.port_text, text=f'Port: {server_port}')

            conn = get_connection_info()
            if conn:
                try: original_disconnect()
                except: pass
                tw(s.status, text='Disconnecting...', color=(1, 1, 0))

                def do_connect(attempt=0):
                    if attempt > 60:
                        tw(s.status, text='Failed', color=(1, 0, 0))
                        return
                    try:
                        foreground = bascenev1.get_foreground_host_session()
                        if isinstance(foreground, MainMenuSession):
                            original_connect_to_party(ip, port)
                            bui.screenmessage(f'Connected to {ip}:{port}', color=(0, 1, 0))
                            tw(s.status, text='Connected', color=(0, 1, 0))
                        else:
                            teck(0.15, lambda: do_connect(attempt + 1))
                    except Exception as e:
                        teck(0.2, lambda: do_connect(attempt + 1))

                teck(0.2, do_connect)
            else:
                original_connect_to_party(ip, port)
                bui.screenmessage(f'Connected to {ip}:{port}', color=(0, 1, 0))
                tw(s.status, text='Connected', color=(0, 1, 0))
        except Exception as e:
            AR.err(f'Failed: {e}')

    def toggle_auto(s):
        if auto_reconnect_enabled:
            stop_auto_reconnect()
            bw(s.auto_btn, label='Auto Reconnect: OFF', color=(0.7, 0.2, 0.2))
        else:
            start_auto_reconnect()
            bw(s.auto_btn, label='Auto Reconnect: ON', color=(0.2, 0.7, 0.2))


class AutoBuyerWindow:
    def __init__(s, source):
        s.w = AR.cw(source=source, size=(340, 410), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(310, 375))
        tw(parent=s.w, text='Auto Buyer', scale=0.95, position=(170, 370), h_align='center', color=(0, 1, 1))
        status = "ON" if auto_buyer_enabled else "OFF"
        status_color = (0, 1, 0) if auto_buyer_enabled else (1, 0, 0)
        s.status_text = tw(parent=s.w, text=f'Status: {status}', position=(170, 332), h_align='center', scale=0.7, color=status_color)
        s.toggle_btn = bw(parent=s.w, label='Turn OFF' if auto_buyer_enabled else 'Turn ON', size=(120, 26), position=(20, 298), on_activate_call=Call(s.toggle), color=(0.7, 0.2, 0.2) if auto_buyer_enabled else (0.2, 0.7, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.65)
        bw(parent=s.w, label='Reset', size=(120, 26), position=(160, 298), on_activate_call=Call(s.reset_all), color=(0.7, 0.3, 0.2), textcolor=(1, 1, 1), button_type='square', text_scale=0.6)
        tw(parent=s.w, text='Item Limits', position=(170, 268), h_align='center', scale=0.5, color=(1, 1, 0.8))
        s.scroll = sw(parent=s.w, size=(300, 210), position=(20, 40))
        s.container = cw(parent=s.scroll, size=(280, 700), background=False)
        s.item_buttons = {}
        s.build_grid()
        gs('swish').play()
    def build_grid(s):
        current_limits = get_limits()
        for child in s.container.get_children(): child.delete()
        s.item_buttons.clear()
        items = list(current_limits.items())
        col_width = 140
        row_height = 30
        num_rows = (len(items) + 1) // 2
        total_h = num_rows * row_height + 60
        for i, (name, limit) in enumerate(items):
            col = i % 2
            row = i // 2
            x = 5 + col * col_width
            y = total_h - (row + 1) * row_height
            limit_str = str(int(limit)) if limit == int(limit) else f"{limit:.2f}".rstrip('0').rstrip('.')
            btn = bw(parent=s.container, label=f'{name}: {limit_str}', size=(130, 26), position=(x, y), on_activate_call=Call(s.edit_item, name), color=(0.25, 0.4, 0.6), textcolor=(1, 1, 1), button_type='square', text_scale=0.5)
            s.item_buttons[name] = btn
        cw(s.container, size=(280, total_h))
    def refresh_list(s):
        current_limits = get_limits()
        for name, btn in s.item_buttons.items():
            try:
                if btn and btn.exists():
                    limit = current_limits.get(name, 0)
                    limit_str = str(int(limit)) if limit == int(limit) else f"{limit:.2f}".rstrip('.')
                    bw(btn, label=f'{name}: {limit_str}')
            except: pass
    def toggle(s):
        global auto_buyer_enabled
        auto_buyer_enabled = not auto_buyer_enabled
        save_enabled_state('buyer', auto_buyer_enabled)
        if auto_buyer_enabled:
            bw(s.toggle_btn, label='Turn OFF', color=(0.7, 0.2, 0.2))
            tw(s.status_text, text='Status: ON', color=(0, 1, 0))
            bui.screenmessage('Auto Buyer ON', color=(0, 1, 0))
        else:
            bw(s.toggle_btn, label='Turn ON', color=(0.2, 0.7, 0.2))
            tw(s.status_text, text='Status: OFF', color=(1, 0, 0))
            bui.screenmessage('Auto Buyer OFF', color=(1, 0.5, 0))
        gs('dingSmall').play()
    def edit_item(s, name):
        EditLimitsWindow(s.w, item_name=name, parent_window=s)
    def reset_all(s):
        global _limits_cache
        save_limits(dict(DEFAULT_LIMITS))
        _limits_cache = None
        bui.screenmessage('Reset!', color=(0, 1, 1)); gs('dingSmallHigh').play()
        s.build_grid()


class EditLimitsWindow:
    def __init__(s, source, item_name, parent_window=None):
        s.item_name = item_name; s.parent_window = parent_window
        s.w = AR.cw(source=source, size=(260, 150), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(230, 115))
        current = str(get_limits().get(item_name, 0))
        tw(parent=s.w, text=f'Set _ {item_name}', scale=0.8, position=(130, 110), h_align='center', color=(1, 1, 0))
        s.input = tw(parent=s.w, text=current, editable=True, scale=0.9, position=(35, 70), size=(190, 28), h_align='center', color=(0.9, 0.9, 0.9))
        tw(parent=s.w, text='(decimal allowed)', position=(130, 48), scale=0.4, h_align='center', color=(0.7, 0.7, 1))
        bw(parent=s.w, label='Save', size=(100, 28), position=(80, 12), on_activate_call=Call(s.save), color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        gs('swish').play()
    def save(s):
        global _limits_cache
        try: value = float(tw(query=s.input).strip())
        except: AR.err('Invalid!'); return
        current_limits = get_limits()
        current_limits[s.item_name] = value
        save_limits(current_limits)
        _limits_cache = None
        bui.screenmessage(f'Saved!', color=(0, 1, 0)); gs('dingSmallHigh').play()
        if s.parent_window:
            try: s.parent_window.build_grid()
            except: pass
        AR.swish(s.w)


class PingWindow:
    def __init__(s, source):
        s.w = AR.cw(source=source, size=(320, 380), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(290, 345))

        tw(parent=s.w, text='Server Ping', scale=1.0, position=(160, 340),
           h_align='center', color=(0, 1, 1))

        s.ping_text = tw(parent=s.w, text='-- ms', scale=2.0, position=(160, 280),
                         h_align='center', color=(1, 1, 0))

        s.status_text = tw(parent=s.w, text='Checking...', scale=0.6, position=(160, 245),
                           h_align='center', color=(0.7, 1, 0.7))

        s.ip_text = tw(parent=s.w, text='IP: --', scale=0.55, position=(160, 215),
                       h_align='center', color=(0.8, 0.8, 1))

        s.port_text = tw(parent=s.w, text='Port: --', scale=0.55, position=(160, 195),
                         h_align='center', color=(0.8, 0.8, 1))

        s.count_text = tw(parent=s.w, text='Pings sent: 0', scale=0.5, position=(160, 165),
                          h_align='center', color=(0.7, 0.7, 1))

        s.best_text = tw(parent=s.w, text='Best: --   Worst: --', scale=0.5, position=(160, 145),
                         h_align='center', color=(0.7, 0.9, 0.7))

        bw(parent=s.w, label='Refresh Now', size=(140, 35), position=(20, 90),
           on_activate_call=s.update_ping,
           color=(0.3, 0.6, 0.3), textcolor=(1, 1, 1),
           button_type='square', text_scale=0.7)

        bw(parent=s.w, label='Send to Chat', size=(140, 35), position=(160, 90),
           on_activate_call=s.send_ping_to_chat,
           color=(0.3, 0.5, 0.8), textcolor=(1, 1, 1),
           button_type='square', text_scale=0.7)

        bw(parent=s.w, label='Reset Stats', size=(280, 30), position=(20, 45),
           on_activate_call=s.reset_stats,
           color=(0.7, 0.3, 0.2), textcolor=(1, 1, 1),
           button_type='square', text_scale=0.7)

        tw(parent=s.w, text='Auto updates every 1s', scale=0.4, position=(160, 15),
           h_align='center', color=(0.6, 0.6, 0.8))

        s.ping_count = 0
        s.best_ping = None
        s.worst_ping = None
        s.current_ping = None
        s.timer = None

        s.update_ping()
        gs('swish').play()

    def update_ping(s):
        try:
            conn = get_connection_info()
            if not conn:
                tw(s.ping_text, text='No Server', color=(1, 0.5, 0))
                tw(s.status_text, text='Not connected', color=(1, 0.5, 0))
                tw(s.ip_text, text='IP: --')
                tw(s.port_text, text='Port: --')
                s._schedule_next()
                return

            ip = getattr(conn, 'address', None)
            port = getattr(conn, 'port', None)

            if not ip or not port:
                tw(s.ping_text, text='N/A', color=(1, 0.5, 0))
                s._schedule_next()
                return

            tw(s.ip_text, text=f'IP: {ip}')
            tw(s.port_text, text=f'Port: {port}')

            ping_ms = s._measure_ping(ip, int(port))

            if ping_ms is None:
                tw(s.ping_text, text='TIMEOUT', color=(1, 0, 0))
                tw(s.status_text, text='No response', color=(1, 0.5, 0))
                s._schedule_next()
                return

            s.current_ping = ping_ms
            s.ping_count += 1

            if s.best_ping is None or ping_ms < s.best_ping:
                s.best_ping = ping_ms
            if s.worst_ping is None or ping_ms > s.worst_ping:
                s.worst_ping = ping_ms

            ping_int = int(ping_ms)
            tw(s.ping_text, text=f'{ping_int} ms')

            if ping_int < 100:
                color = (0, 1, 0)
                status = 'Excellent'
            elif ping_int < 200:
                color = (0.5, 1, 0)
                status = 'Good'
            elif ping_int < 400:
                color = (1, 1, 0)
                status = 'Average'
            elif ping_int < 800:
                color = (1, 0.5, 0)
                status = 'Poor'
            else:
                color = (1, 0, 0)
                status = 'Bad'

            tw(s.ping_text, color=color)
            tw(s.status_text, text=status, color=color)
            tw(s.count_text, text=f'Pings sent: {s.ping_count}')
            tw(s.best_text, text=f'Best: {int(s.best_ping)}   Worst: {int(s.worst_ping)}')

        except Exception as e:
            print(f"Ping update error: {e}")
            tw(s.ping_text, text='Error', color=(1, 0, 0))

        s._schedule_next()

    def _measure_ping(s, ip, port):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(2.0)
            start = time.time()
            try:
                sock.connect((ip, port))
                latency = (time.time() - start) * 1000
                return latency
            except:
                return None
            finally:
                try: sock.close()
                except: pass
        except:
            return None

    def _schedule_next(s):
        try:
            if s.timer:
                try: s.timer.cancel()
                except: pass
            s.timer = teck(1.0, s.update_ping)
        except: pass

    def send_ping_to_chat(s):
        try:
            if s.current_ping is not None:
                safe_chat_send(f'Ping: {int(s.current_ping)} ms')
                bui.screenmessage('Ping sent to chat', color=(0, 1, 0))
                gs('dingSmall').play()
            else:
                AR.err('No ping data yet!')
        except Exception as e:
            AR.err(f'Error: {e}')

    def reset_stats(s):
        s.ping_count = 0
        s.best_ping = None
        s.worst_ping = None
        tw(s.count_text, text='Pings sent: 0')
        tw(s.best_text, text='Best: --   Worst: --')
        bui.screenmessage('Stats reset', color=(0, 1, 1))
        gs('dingSmallHigh').play()


class FilterWindow:
    def __init__(s, source):
        s.w = AR.cw(source=source, size=(340, 420), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(310, 385))

        tw(parent=s.w, text='Word Filter', scale=1.0, position=(170, 380),
           h_align='center', color=(0, 1, 1))

        s.status_text = tw(parent=s.w, text='Filter: ON' if filter_enabled else 'Filter: OFF',
                           scale=0.6, position=(170, 355),
                           h_align='center',
                           color=(0, 1, 0) if filter_enabled else (1, 0.5, 0))

        tw(parent=s.w, text='Banned Words:', scale=0.55, position=(170, 330),
           h_align='center', color=(1, 1, 1))

        s.scroll = sw(parent=s.w, size=(300, 180), position=(20, 140))
        s.container = cw(parent=s.scroll, size=(280, 400), background=False)
        s.item_buttons = []
        s.build_grid()

        bw(parent=s.w, label='+ Add', size=(90, 30), position=(20, 95),
           on_activate_call=s.add_word,
           color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1),
           button_type='square', text_scale=0.7)

        bw(parent=s.w, label='Clear All', size=(90, 30), position=(125, 95),
           on_activate_call=s.clear_all,
           color=(0.7, 0.3, 0.2), textcolor=(1, 1, 1),
           button_type='square', text_scale=0.7)

        s.toggle_btn = bw(parent=s.w, label='ON' if filter_enabled else 'OFF', size=(90, 30), position=(230, 95),
                          on_activate_call=s.toggle,
                          color=(0.2, 0.7, 0.2) if filter_enabled else (0.7, 0.2, 0.2),
                          textcolor=(1, 1, 1), button_type='square', text_scale=0.75)

        tw(parent=s.w, text='Reply:', scale=0.55, position=(170, 65),
           h_align='center', color=(1, 1, 1))

        s.reply_input = tw(parent=s.w, text=get_filter_reply(), editable=True,
                           scale=0.8, position=(30, 30), size=(280, 28),
                           h_align='center', color=(0.9, 0.9, 0.9))

        bw(parent=s.w, label='Save Reply', size=(120, 28), position=(110, -5),
           on_activate_call=s.save_reply,
           color=(0.3, 0.5, 0.8), textcolor=(1, 1, 1),
           button_type='square', text_scale=0.65)

        gs('swish').play()

    def build_grid(s):
        for child in s.container.get_children(): child.delete()
        s.item_buttons.clear()

        words = get_filter_words()
        row_height = 30
        total_h = len(words) * row_height + 20

        if not words:
            tw(parent=s.container, text='No banned words',
               position=(140, 60), scale=0.7, color=(1, 0.5, 0),
               h_align='center')
        else:
            for i, word in enumerate(words):
                y = total_h - (i + 1) * row_height
                tw(parent=s.container, text=f'{i+1}. {word}',
                   position=(10, y), scale=0.6, color=(1, 1, 1),
                   maxwidth=220, h_align='left')
                bw(parent=s.container, label='X', size=(28, 24), position=(240, y),
                   on_activate_call=lambda w=word: s.delete_word(w),
                   color=(0.7, 0.2, 0.2), textcolor=(1, 1, 1),
                   button_type='square', text_scale=0.6)

        cw(s.container, size=(280, max(60, total_h)))

    def add_word(s):
        def _save():
            w = tw(query=word_input).strip().lower()
            if not w:
                AR.err('Enter a word!')
                return
            words = get_filter_words()
            if w in words:
                AR.err('Word already exists!')
                return
            words.append(w)
            save_filter_words(words)
            bui.screenmessage(f'Added: {w}', color=(0, 1, 0))
            gs('dingSmallHigh').play()
            AR.swish(win)
            s.build_grid()

        win = AR.cw(source=s.w, size=(300, 160), ps=AR.UIS() * 0.3)
        AR.add_close_button(win, position=(270, 125))
        tw(parent=win, text='New Banned Word:', scale=0.7, position=(150, 120),
           h_align='center', color=(1, 1, 1))
        word_input = tw(parent=win, text='', editable=True, scale=0.85,
                        position=(30, 75), size=(240, 30),
                        h_align='center', color=(0.9, 0.9, 0.9))
        bw(parent=win, label='Save', size=(100, 30), position=(100, 20),
           on_activate_call=_save,
           color=(0.2, 0.7, 0.3), textcolor=(1, 1, 1),
           button_type='square', text_scale=0.7)

    def delete_word(s, word):
        words = get_filter_words()
        if word in words:
            words.remove(word)
            save_filter_words(words)
            bui.screenmessage(f'Removed: {word}', color=(1, 0.5, 0))
            gs('dingSmallLow').play()
            s.build_grid()

    def clear_all(s):
        save_filter_words([])
        bui.screenmessage('Cleared!', color=(1, 0.5, 0))
        gs('dingSmallLow').play()
        s.build_grid()

    def toggle(s):
        global filter_enabled
        filter_enabled = not filter_enabled
        save_enabled_state('filter', filter_enabled)
        if filter_enabled:
            bw(s.toggle_btn, label='ON', color=(0.2, 0.7, 0.2))
            tw(s.status_text, text='Filter: ON', color=(0, 1, 0))
        else:
            bw(s.toggle_btn, label='OFF', color=(0.7, 0.2, 0.2))
            tw(s.status_text, text='Filter: OFF', color=(1, 0.5, 0))
        gs('dingSmall').play()

    def save_reply(s):
        value = tw(query=s.reply_input).strip()
        save_filter_reply(value if value else 'u')
        bui.screenmessage(f'Reply set: {value}', color=(0, 1, 0))
        gs('dingSmallHigh').play()


class EditPlaceWindow:
    def __init__(s, source, mods_button):
        s.mods_button = mods_button
        s.step = 5

        try:
            pos = mods_button.get_position()
            s.current_x, s.current_y = float(pos[0]), float(pos[1])
        except:
            s.current_x, s.current_y = 0.0, 0.0

        s.parent_w, s.parent_h = 1920.0, 1080.0
        try:
            parent = mods_button.get_parent()
            if parent:
                psize = parent.get_size()
                s.parent_w, s.parent_h = float(psize[0]), float(psize[1])
        except:
            pass

        s.w = AR.cw(source=source, size=(340, 320), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(310, 285))

        tw(parent=s.w, text='Edit Button Place', scale=0.95, position=(170, 280),
           h_align='center', color=(0, 1, 1))

        s.pos_text = tw(parent=s.w, text=f'X: {int(s.current_x)}   Y: {int(s.current_y)}',
                        position=(170, 235), h_align='center', scale=0.7,
                        color=(1, 1, 0))

        tw(parent=s.w, text=f'Step: {s.step}px',
           position=(170, 215), h_align='center', scale=0.45,
           color=(0.7, 0.7, 1))

        arrow_size = (55, 45)
        arrow_color = (0.3, 0.5, 0.8)
        cx = 170

        bw(parent=s.w, label='^', size=arrow_size,
           position=(cx - 27, 155),
           on_activate_call=s.move_up,
           color=arrow_color, textcolor=(1, 1, 1),
           button_type='square', text_scale=1.2)

        bw(parent=s.w, label='<', size=arrow_size,
           position=(cx - 110, 100),
           on_activate_call=s.move_left,
           color=arrow_color, textcolor=(1, 1, 1),
           button_type='square', text_scale=1.2)

        bw(parent=s.w, label='>', size=arrow_size,
           position=(cx + 55, 100),
           on_activate_call=s.move_right,
           color=arrow_color, textcolor=(1, 1, 1),
           button_type='square', text_scale=1.2)

        bw(parent=s.w, label='v', size=arrow_size,
           position=(cx - 27, 45),
           on_activate_call=s.move_down,
           color=arrow_color, textcolor=(1, 1, 1),
           button_type='square', text_scale=1.2)

        bw(parent=s.w, label='Reset to Default', size=(200, 32),
           position=(70, 5),
           on_activate_call=s.reset,
           color=(0.7, 0.3, 0.2),
           textcolor=(1, 1, 1), button_type='square', text_scale=0.7)

        gs('swish').play()

    def move_up(s):
        s.current_y += s.step
        s.apply_position()

    def move_down(s):
        s.current_y -= s.step
        s.apply_position()

    def move_left(s):
        s.current_x -= s.step
        s.apply_position()

    def move_right(s):
        s.current_x += s.step
        s.apply_position()

    def apply_position(s):
        try:
            max_x = max(0, s.parent_w - 85)
            max_y = max(0, s.parent_h - 25)
            if s.current_x < 0: s.current_x = 0
            if s.current_y < 0: s.current_y = 0
            if s.current_x > max_x: s.current_x = max_x
            if s.current_y > max_y: s.current_y = max_y

            bw(s.mods_button, position=(s.current_x, s.current_y))
            tw(s.pos_text, text=f'X: {int(s.current_x)}   Y: {int(s.current_y)}')
            save_mods_button_position(s.current_x, s.current_y)
            gs('click01').play()
        except Exception as e:
            print(f"Move error: {e}")

    def reset(s):
        try:
            default_x = s.parent_w - 110
            default_y = s.parent_h - 155
        except:
            default_x, default_y = 0, 0

        s.current_x, s.current_y = float(default_x), float(default_y)
        s.apply_position()

        bui.screenmessage('Reset!', color=(0, 1, 1))
        gs('dingSmallHigh').play()


class RadarCommandWindow:
    """Set the one chat command to run when a saved account joins."""
    def __init__(s, source, account_id, player_name, parent_window=None):
        s.account_id = str(account_id)
        s.player_name = str(player_name)
        s.parent_window = parent_window
        saved = get_radar_players().get(s.account_id, {})
        command = str(saved.get('command', 'k'))
        s.w = AR.cw(source=source, size=(290, 205), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(260, 170))
        tw(parent=s.w, text='Radar Command', scale=0.85,
           position=(145, 165), h_align='center', color=(0, 1, 1))
        tw(parent=s.w, text=s.player_name[:28], scale=0.55,
           position=(145, 137), h_align='center', color=(1, 1, 1))
        tw(parent=s.w, text='Command code (example: k)', scale=0.5,
           position=(145, 105), h_align='center', color=(0.8, 0.8, 1))
        s.command_input = tw(parent=s.w, text=command, editable=True,
           scale=0.85, position=(35, 70), size=(220, 28),
           h_align='center', color=(0.9, 0.9, 0.9))
        bw(parent=s.w, label='Save', size=(110, 30), position=(90, 20),
           on_activate_call=Call(s.save), color=(0.2, 0.7, 0.3),
           textcolor=(1, 1, 1), button_type='square', text_scale=0.7)
        gs('swish').play()

    def save(s):
        command = tw(query=s.command_input).strip().lstrip('%').strip()
        if not re.fullmatch(r'[A-Za-z0-9_]{1,24}', command):
            AR.err('Use 1-24 letters, numbers or underscore!')
            return
        players = get_radar_players()
        players[s.account_id] = {
            'name': s.player_name[:64],
            'command': command,
        }
        save_radar_players(players)
        bui.screenmessage('Radar player saved!', color=(0, 1, 0))
        gs('dingSmallHigh').play()
        if s.parent_window:
            s.parent_window.build_lists()
        AR.swish(s.w)


class RadarWindow:
    def __init__(s, source):
        s.w = AR.cw(source=source, size=(390, 535), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(360, 500))
        tw(parent=s.w, text='Player Radar', scale=1.0,
           position=(195, 500), h_align='center', color=(0, 1, 1))
        tw(parent=s.w, text='ONLINE PLAYERS  •  Add by stable account ID',
           scale=0.48, position=(195, 465), h_align='center', color=(1, 1, 0.8))
        s.online_scroll = sw(parent=s.w, size=(350, 155), position=(20, 300))
        s.online_container = cw(parent=s.online_scroll, size=(330, 160), background=False)
        tw(parent=s.w, text='SAVED PLAYERS', scale=0.55,
           position=(195, 280), h_align='center', color=(0.7, 1, 0.8))
        s.saved_scroll = sw(parent=s.w, size=(350, 155), position=(20, 105))
        s.saved_container = cw(parent=s.saved_scroll, size=(330, 160), background=False)
        s.status_text = tw(parent=s.w,
            text='Radar: ON' if radar_enabled else 'Radar: OFF',
            scale=0.55, position=(195, 78), h_align='center',
            color=(0, 1, 0) if radar_enabled else (1, 0.5, 0))
        s.toggle_btn = bw(parent=s.w,
            label='Turn OFF' if radar_enabled else 'Turn ON',
            size=(140, 28), position=(55, 35),
            on_activate_call=Call(s.toggle),
            color=(0.7, 0.2, 0.2) if radar_enabled else (0.2, 0.7, 0.2),
            textcolor=(1, 1, 1), button_type='square', text_scale=0.65)
        bw(parent=s.w, label='Refresh', size=(110, 28), position=(220, 35),
           on_activate_call=Call(s.build_lists), color=(0.25, 0.45, 0.7),
           textcolor=(1, 1, 1), button_type='square', text_scale=0.65)
        s.build_lists()
        gs('swish').play()

    def build_lists(s):
        for child in s.online_container.get_children():
            child.delete()
        for child in s.saved_container.get_children():
            child.delete()

        saved = get_radar_players()
        online = []
        try:
            for entry in get_roster() or []:
                account_id = _roster_account_id(entry)
                cid = _roster_client_id(entry)
                name = _roster_player_name(entry)
                # Show every roster player, even when the host does not expose
                # a stable account identifier for that player.
                online.append((account_id, name, cid))
        except Exception as exc:
            print(f'Radar roster error: {exc}')

        row_h = 42
        online_h = max(160, len(online) * row_h + 10)
        for i, (account_id, name, cid) in enumerate(online):
            y = online_h - (i + 1) * row_h
            cid_text = str(cid) if cid is not None else '?'
            tw(parent=s.online_container,
               text=f'{name[:21]}  |  CID {cid_text}', scale=0.43,
               position=(5, y + 15), color=(0.9, 0.9, 0.9))
            if account_id:
                already = account_id in saved
                tw(parent=s.online_container, text=account_id[:34], scale=0.31,
                   position=(5, y + 1), color=(0.65, 0.75, 0.9))
                bw(parent=s.online_container,
                   label='Edit' if already else 'Add', size=(58, 28),
                   position=(265, y + 5),
                   on_activate_call=Call(s.open_player, account_id, name),
                   color=(0.3, 0.5, 0.75) if already else (0.2, 0.65, 0.35),
                   textcolor=(1, 1, 1), button_type='square', text_scale=0.55)
            else:
                tw(parent=s.online_container, text='Stable ID unavailable',
                   scale=0.31, position=(5, y + 1), color=(1, 0.65, 0.4))
        if not online:
            tw(parent=s.online_container, text='No players online',
               scale=0.48, position=(165, 75), h_align='center', color=(1, 0.7, 0.5))
        cw(s.online_container, size=(330, online_h))

        saved_items = list(saved.items())
        saved_h = max(160, len(saved_items) * row_h + 10)
        for i, (account_id, info) in enumerate(saved_items):
            y = saved_h - (i + 1) * row_h
            name = str(info.get('name', 'Unknown'))
            command = str(info.get('command', 'k'))
            tw(parent=s.saved_container,
               text=f'{name[:18]}  |  %{command}', scale=0.43,
               position=(5, y + 15), color=(0.9, 0.9, 0.9))
            tw(parent=s.saved_container, text=str(account_id)[:34], scale=0.32,
               position=(5, y + 1), color=(0.65, 0.75, 0.9))
            bw(parent=s.saved_container, label='Edit', size=(48, 28),
               position=(235, y + 5),
               on_activate_call=Call(s.open_player, account_id, name),
               color=(0.3, 0.5, 0.75), textcolor=(1, 1, 1),
               button_type='square', text_scale=0.5)
            bw(parent=s.saved_container, label='X', size=(30, 28),
               position=(285, y + 5),
               on_activate_call=Call(s.delete_player, account_id),
               color=(0.7, 0.2, 0.2), textcolor=(1, 1, 1),
               button_type='square', text_scale=0.55)
        if not saved_items:
            tw(parent=s.saved_container, text='No saved players yet',
               scale=0.48, position=(165, 75), h_align='center', color=(1, 0.7, 0.5))
        cw(s.saved_container, size=(330, saved_h))

    def open_player(s, account_id, name):
        RadarCommandWindow(s.w, account_id, name, parent_window=s)

    def delete_player(s, account_id):
        players = get_radar_players()
        players.pop(account_id, None)
        save_radar_players(players)
        bui.screenmessage('Radar player removed', color=(1, 0.5, 0))
        s.build_lists()

    def toggle(s):
        global radar_enabled, radar_seen_account_ids
        radar_enabled = not radar_enabled
        if radar_enabled:
            # Re-check currently online saved players after the user enables radar.
            radar_seen_account_ids = set()
        save_radar_enabled(radar_enabled)
        bw(s.toggle_btn, label='Turn OFF' if radar_enabled else 'Turn ON',
           color=(0.7, 0.2, 0.2) if radar_enabled else (0.2, 0.7, 0.2))
        tw(s.status_text, text='Radar: ON' if radar_enabled else 'Radar: OFF',
           color=(0, 1, 0) if radar_enabled else (1, 0.5, 0))
        gs('dingSmall').play()


def radar_check():
    """Run each saved player's configured command once per observed join."""
    global radar_seen_account_ids
    try:
        roster = get_roster() or []
        if not radar_enabled:
            radar_seen_account_ids = {
                account_id for account_id in
                (_roster_account_id(entry) for entry in roster) if account_id
            }
            return
        saved = get_radar_players()
        previous = set(radar_seen_account_ids)
        present = set()
        for entry in roster:
            account_id = _roster_account_id(entry)
            cid = _roster_client_id(entry)
            if not account_id:
                continue
            info = saved.get(account_id)
            if account_id in previous:
                present.add(account_id)
                continue
            if not isinstance(info, dict):
                present.add(account_id)
                continue
            command = str(info.get('command', '')).strip().lstrip('%')
            if not re.fullmatch(r'[A-Za-z0-9_]{1,24}', command):
                present.add(account_id)
                continue
            # Keep it pending if the command could not be sent; next scan retries.
            if cid is not None and safe_chat_send(f'%{command} {cid}'):
                present.add(account_id)
                push(f"Radar: {info.get('name', 'Player')} joined", color=(0, 1, 1))
        radar_seen_account_ids = present
    except Exception as exc:
        print(f'Radar check error: {exc}')


class ModsMenu:
    def __init__(s, source):
        s.mods_button_ref = source
        s.w = AR.cw(source=source, size=(400, 620), ps=AR.UIS() * 0.3)
        AR.add_close_button(s.w, position=(370, 580))

        tw(parent=s.w, text='Mods Menu', scale=1.2, position=(200, 575), h_align='center', color=(0, 1, 1))

        s.scroll = sw(parent=s.w, size=(340, 520), position=(30, 25))
        s.container = cw(parent=s.scroll, size=(320, 1000), background=False)

        buttons = [
            ('Calculator', Calculator, (0, 0.3, 0.8)),
            ('Auto Buyer', AutoBuyerWindow, (0.2, 0.6, 0.8)),
            ('Auto React', ReactionEditorWindow, (0.8, 0.5, 0.2)),
            ('Auto Reply', AutoReplyEditorWindow, (0.3, 0.7, 0.4)),
            ('Chat Translator', ChatTranslatorWindow, (0.15, 0.65, 0.65)),
            ('Spam', SpamWindow, (0.8, 0.3, 0.3)),
            ('Reconnect', ReconnectWindow, (0.4, 0.6, 0.4)),
            ('Ping', PingWindow, (0.3, 0.7, 0.9)),
            ('Filter', FilterWindow, (0.7, 0.4, 0.9)),
            ('Player Radar', RadarWindow, (0.15, 0.55, 0.55)),
            ('Edit Place', None, (0.6, 0.4, 0.7)),
        ]

        s.item_buttons = []
        y_pos = 940
        for label, cls, color in buttons:
            btn = bw(
                parent=s.container,
                label=label,
                size=(300, 55),
                position=(10, y_pos),
                on_activate_call=lambda c=cls: s.open_window(c),
                color=color,
                textcolor=(1, 1, 1),
                button_type='square',
                text_scale=0.8
            )
            s.item_buttons.append(btn)
            y_pos -= 65

        cw(s.container, size=(320, 1000))

        gs('swish').play()

    def open_window(s, cls):
        gs('swish').play()
        try:
            AR.swish(s.w)
            if cls is None:
                if s.mods_button_ref is not None:
                    teck(0.15, lambda: EditPlaceWindow(s.w, s.mods_button_ref))
                else:
                    bui.screenmessage('Mods button not found!', color=(1, 0, 0))
            else:
                teck(0.15, lambda: cls(s.w))
        except Exception as e:
            print(f"Open window error: {e}")


SELL_PATTERN = re.compile(r'Sell ID:\s*(\w+)')
BUY_PATTERN = re.compile(r'(\w+):\s*Buy\s*<\s*([\d,]+)\s+(\w+)\s*\([^)]+\)\s*>\s*for\s*([\d,]+)\s*coins(?:\?.*)?')


def _remember_processed(store, key, max_items=1000):
    if key in store:
        return False
    store.add(key)
    while len(store) > max_items:
        try:
            store.pop()
        except KeyError:
            break
    return True


def process_sell(item_id):
    key = str(item_id).strip()
    if not key or key in processed_sell_ids:
        return False
    # Mark only after the chat command has actually been accepted locally.
    if safe_chat_send(f"b {key}"):
        _remember_processed(processed_sell_ids, key)
        return True
    return False


def process_buy(item_id, count, item_name, total_price):
    try:
        count = int(count)
        total_price = int(total_price)
        item_name = str(item_name).lower().strip()
        item_id = str(item_id).strip()
        if not item_id or count <= 0 or total_price < 0:
            return False
        bid_key = f"{item_id}_{item_name}_{count}_{total_price}"
        if bid_key in processed_buy_ids:
            return False
        current_limits = _get_cached_limits()
        if item_name not in current_limits:
            sent = safe_chat_send("0 ")
        else:
            unit_price = total_price / count
            sent = safe_chat_send("1 " if unit_price <= float(current_limits[item_name]) else "0 ")
        if sent:
            _remember_processed(processed_buy_ids, bid_key, 1500)
        return sent
    except Exception as exc:
        print(f'Auto Buyer processing error: {exc}')
        return False


def check_reaction(msg):
    global my_own_client_id, my_own_display_num
    if not auto_react_enabled: return
    try:
        if my_own_client_id is None and my_own_display_num is None:
            get_my_ids()
        current_reactions = get_reactions()
        current_cooldowns = get_cooldowns()
        sender = None; content = msg
        if ': ' in msg:
            parts = msg.split(': ', 1)
            sender = parts[0].strip(); content = parts[1].strip()
        content_lower = content.lower()

        for trigger, response in current_reactions.items():
            trigger_lower = trigger.lower()
            esc_trigger = re.escape(trigger_lower)

            pattern = rf'(?:^|[\s/])%?\s*{esc_trigger}\s*%?\s*(\d+)'
            m = re.search(pattern, content_lower)
            if not m:
                continue

            try:
                target_num = int(m.group(1))
            except:
                continue

            is_target_me = False
            if my_own_client_id is not None and target_num == my_own_client_id:
                is_target_me = True
            elif my_own_display_num is not None and target_num == my_own_display_num:
                is_target_me = True

            if is_target_me:
                cd_time = current_cooldowns.get(trigger, DEFAULT_COOLDOWN)
                current_time = time.time()
                cd_key = f"{trigger_lower}_{sender or 'unknown'}"
                last_time = react_cooldown.get(cd_key, 0)
                if current_time - last_time < cd_time: break
                react_cooldown[cd_key] = current_time
                if len(react_cooldown) > 50:
                    now = time.time()
                    to_del = [k for k, v in react_cooldown.items() if now - v > 300]
                    for k in to_del: del react_cooldown[k]
                safe_chat_send(response)
                try: gs('dingSmall').play()
                except: pass
                break
    except Exception as e:
        print(f"React error: {e}")


CALC_PATTERN = re.compile(r'^(\d+(?:\.\d+)?)\s*([\+\-\*\/\^×÷xX])\s*(\d+(?:\.\d+)?)$')


def detect_calculation(message):
    expression = message.replace('×', '*').replace('÷', '/')
    expression = expression.replace('x', '*').replace('X', '*')
    match = CALC_PATTERN.match(expression.strip())
    if not match: return None
    num1 = float(match.group(1)); op = match.group(2); num2 = float(match.group(3))
    try:
        if op == '+': result = num1 + num2
        elif op == '-': result = num1 - num2
        elif op == '*': result = num1 * num2
        elif op == '/':
            if num2 == 0: return None
            result = num1 / num2
        elif op == '^': result = num1 ** num2
        else: return None
        result_str = str(int(result)) if result == int(result) else str(round(result, 10))
        op_display = {'+': '+', '-': '-', '*': '×', '/': '÷', '^': '^'}.get(op, op)
        return f"{match.group(1)} {op_display} {match.group(3)} = {result_str}"
    except: return None


def check_spam_command(msg):
    global spam_active
    try:
        content = msg
        if ': ' in msg:
            _, content = msg.split(': ', 1)
        content = content.strip()
        content_lower = content.lower()

        if content_lower in ('spam on',):
            start_spam(spam_message if spam_message else 'spam', spam_delay)
            return True

        if content_lower in ('spam off', 'stop spam'):
            stop_spam()
            return True

        match = re.match(r'^spam\s+(.+?)\s+([\d.]+)\s*$', content_lower)
        if match:
            message = match.group(1).strip()
            try: delay = float(match.group(2))
            except: return False
            if delay <= 0: delay = 2.0
            if spam_active: stop_spam()
            start_spam(message, delay); return True
    except Exception as e: print(f"Spam command error: {e}")
    return False


def auto_reconnect_check():
    global auto_reconnect_enabled, server_ip, server_port, auto_reconnect_busy

    if not auto_reconnect_enabled:
        return

    try:
        conn = get_connection_info()

        if not conn and server_ip and server_ip != "127.0.0.1" and not auto_reconnect_busy:
            auto_reconnect_busy = True
            push("Auto Reconnecting...", color=(1, 1, 0))

            def try_connect(attempt=0):
                global auto_reconnect_busy
                try:
                    if not auto_reconnect_enabled:
                        auto_reconnect_busy = False
                        return

                    if get_connection_info():
                        push("Reconnected!", color=(0, 1, 0))
                        auto_reconnect_busy = False
                        return

                    if attempt > 40:
                        auto_reconnect_busy = False
                        return

                    foreground = bascenev1.get_foreground_host_session()
                    if isinstance(foreground, MainMenuSession):
                        push(f"Connecting... (try {attempt+1})", color=(1, 1, 0))
                        try:
                            original_connect_to_party(server_ip, server_port)
                        except Exception as e:
                            print(f"Auto connect attempt {attempt} error: {e}")

                        teck(0.5, lambda: try_connect(attempt + 1))
                    else:
                        teck(0.3, lambda: try_connect(attempt))
                except Exception as e:
                    print(f"Auto reconnect error: {e}")
                    teck(0.5, lambda: try_connect(attempt + 1))

            try_connect()
    except Exception as e:
        print(f"Auto reconnect check error: {e}")


def start_auto_reconnect():
    global auto_reconnect_enabled, auto_reconnect_busy
    auto_reconnect_enabled = True
    auto_reconnect_busy = False
    push("Auto Reconnect: ON", color=(0, 1, 0))


def stop_auto_reconnect():
    global auto_reconnect_enabled, auto_reconnect_busy
    auto_reconnect_enabled = False
    auto_reconnect_busy = False
    push("Auto Reconnect: OFF", color=(1, 0.5, 0))


# ba_meta require api 9
# ba_meta export babase.Plugin
class byMahyar(Plugin):
    def __init__(s):
        global my_own_name
        try: my_own_name = APP.plus.get_v1_account_name()
        except: my_own_name = None

        s.last_msg_hash = ""
        s.last_calc_hash = ""

        teck(0.5, s.ear)
        teck(0.5, s.calc_ear)
        teck(1, s.reconnect_ear)
        teck(1.0, s.radar_ear)

        from bauiv1lib import party
        install_chat_translator_hook(party)
        o = party.PartyWindow.__init__

        def e(self, *a, **k):
            r = o(self, *a, **k)
            teck(0.5, get_my_ids)

            default_x = self._width - 110
            default_y = self._height - 155
            saved_x, saved_y = get_mods_button_position(default_x, default_y)

            try:
                saved_x = float(saved_x)
                saved_y = float(saved_y)
            except:
                saved_x, saved_y = float(default_x), float(default_y)

            b_mods = AR.bw(
                position=(saved_x, saved_y),
                parent=self._root_widget,
                size=(85, 25),
                label='Mods',
                color=(0.3, 0.5, 0.8)
            )
            bw(b_mods, on_activate_call=lambda: s.delayed_open(ModsMenu, b_mods))

            return r

        party.PartyWindow.__init__ = e

    def ear(s):
        try:
            messages = GCM() or []
            teck(0.15, s.ear)
            current = tuple(str(item) for item in messages)
            previous = getattr(s, '_chat_snapshot', ())
            if current == previous:
                return
            overlap = 0
            max_overlap = min(len(previous), len(current))
            for size in range(max_overlap, 0, -1):
                if previous[-size:] == current[:size]:
                    overlap = size
                    break
            if not previous:
                new_messages = current[-1:]
            elif overlap:
                new_messages = current[overlap:]
            else:
                # History may have been reset or truncated; process the newest
                # entry once instead of replaying the entire chat log.
                new_messages = current[-1:]
            s._chat_snapshot = current

            for msg in new_messages:
                try:
                    if auto_buyer_enabled:
                        sell_match = SELL_PATTERN.search(msg)
                        if sell_match:
                            process_sell(sell_match.group(1))
                        buy_match = BUY_PATTERN.search(msg)
                        if buy_match:
                            process_buy(
                                buy_match.group(1),
                                int(buy_match.group(2).replace(',', '')),
                                buy_match.group(3).lower(),
                                int(buy_match.group(4).replace(',', ''))
                            )
                except Exception as exc:
                    print(f'Auto Buyer message error: {exc}')
                try:
                    check_spam_command(msg)
                except Exception as exc:
                    print(f'Spam command handler error: {exc}')
                try:
                    check_auto_reply(msg)
                except Exception as exc:
                    print(f'Auto Reply handler error: {exc}')
                try:
                    check_filter(msg)
                except Exception as exc:
                    print(f'Filter handler error: {exc}')
                try:
                    check_reaction(msg)
                except Exception as exc:
                    print(f'Auto React handler error: {exc}')
        except Exception as e:
            try:
                teck(0.25, s.ear)
            except Exception:
                pass
            print(f"Error in ear: {e}")

    def calc_ear(s):
        try:
            messages = GCM() or []
            teck(0.2, s.calc_ear)
            current = tuple(str(item) for item in messages)
            previous = getattr(s, '_calc_chat_snapshot', ())
            if current == previous:
                return
            overlap = 0
            for size in range(min(len(previous), len(current)), 0, -1):
                if previous[-size:] == current[:size]:
                    overlap = size
                    break
            if not previous:
                new_messages = current[-1:]
            elif overlap:
                new_messages = current[overlap:]
            else:
                new_messages = current[-1:]
            s._calc_chat_snapshot = current
            for last_msg in new_messages:
                try:
                    if not is_own_chat_message(last_msg):
                        continue
                    if ': ' not in last_msg:
                        continue
                    content = last_msg.split(': ', 1)[1].strip()
                    result = detect_calculation(content)
                    if result:
                        safe_chat_send(result)
                except Exception as exc:
                    print(f'Calculator message error: {exc}')
        except Exception as e:
            try:
                teck(0.25, s.calc_ear)
            except Exception:
                pass
            print(f"Error in calc_ear: {e}")

    def reconnect_ear(s):
        try:
            teck(2.0, s.reconnect_ear)
            auto_reconnect_check()
        except Exception as e:
            try:
                teck(2.0, s.reconnect_ear)
            except:
                pass
            print(f"Error in reconnect_ear: {e}")

    def radar_ear(s):
        try:
            teck(1.0, s.radar_ear)
            radar_check()
        except Exception as e:
            print(f"Error in radar_ear: {e}")

    def delayed_open(s, cls, btn):
        teck(0.05, lambda: cls(btn))