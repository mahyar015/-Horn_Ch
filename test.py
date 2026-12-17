
# ba_meta require api 9

from babase import Plugin
from bauiv1 import (
    containerwidget as cw,
    buttonwidget as bw,
    textwidget as tw,
    get_special_widget as gsw,
    getsound as gs,
    UIScale as uis,
    app as APP,
    Call,
)

import bauiv1 as bui
import ast
import math


# =========================================================
# UI HELPERS - Same structure as Mahyar.py
# =========================================================

class AR:

    @classmethod
    def UIS(c):
        i = APP.ui_v1.uiscale
        return [
            1.5 if i == uis.SMALL else
            1.1 if i == uis.MEDIUM else
            0.8
        ][0]

    @classmethod
    def cw(c, source, size, color=(0.96, 0.96, 0.96)):
        origin = source.get_screen_space_center() if source else None

        root = cw(
            parent=gsw('overlay_stack'),
            size=size,
            scale=c.UIS(),
            transition='in_scale',
            color=color,
            background=True,
            scale_origin_stack_offset=origin
        )

        cw(
            root,
            on_outside_click_call=Call(close_window, root)
        )

        return root

    @classmethod
    def button(c, **kwargs):
        return bw(
            **kwargs,
            textcolor=(1, 1, 1),
            enable_sound=False,
            button_type='square'
        )


def close_window(widget):
    try:
        gs('swish').play()
        cw(widget, transition='out_scale')
    except Exception:
        pass


# =========================================================
# POSITION SETTINGS
# =========================================================

BUTTON_WIDTH = 90
BUTTON_HEIGHT = 28

def get_button_position(default_x, default_y):
    try:
        x = APP.config.get('mah_calc_button_x', default_x)
        y = APP.config.get('mah_calc_button_y', default_y)
        return float(x), float(y)
    except Exception:
        return float(default_x), float(default_y)


def save_button_position(x, y):
    try:
        APP.config['mah_calc_button_x'] = float(x)
        APP.config['mah_calc_button_y'] = float(y)
        APP.config.commit()
    except Exception:
        pass


# =========================================================
# SAFE SCIENTIFIC CALCULATOR
# =========================================================

def factorial(value):
    if int(value) != value:
        raise ValueError('Factorial requires an integer')

    value = int(value)

    if value < 0 or value > 170:
        raise ValueError('Invalid factorial')

    return math.factorial(value)


FUNCTIONS = {
    'sin': lambda x: math.sin(math.radians(x)),
    'cos': lambda x: math.cos(math.radians(x)),
    'tan': lambda x: math.tan(math.radians(x)),
    'asin': lambda x: math.degrees(math.asin(x)),
    'acos': lambda x: math.degrees(math.acos(x)),
    'atan': lambda x: math.degrees(math.atan(x)),
    'sqrt': math.sqrt,
    'log': math.log10,
    'ln': math.log,
    'abs': abs,
    'floor': math.floor,
    'ceil': math.ceil,
    'factorial': factorial,
}

CONSTANTS = {
    'pi': math.pi,
    'e': math.e,
}


def safe_calculate(expression):

    if not expression or len(expression) > 120:
        raise ValueError('Invalid expression')

    expression = (
        expression
        .replace('×', '*')
        .replace('÷', '/')
        .replace('^', '**')
    )

    tree = ast.parse(expression, mode='eval')

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError('Invalid value')

        if isinstance(node, ast.Name):
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError('Unknown name')

        if isinstance(node, ast.UnaryOp):
            value = evaluate(node.operand)

            if isinstance(node.op, ast.UAdd):
                return value

            if isinstance(node.op, ast.USub):
                return -value

            raise ValueError('Invalid operator')

        if isinstance(node, ast.BinOp):

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Add):
                return left + right

            if isinstance(node.op, ast.Sub):
                return left - right

            if isinstance(node.op, ast.Mult):
                return left * right

            if isinstance(node.op, ast.Div):
                return left / right

            if isinstance(node.op, ast.Mod):
                return left % right

            if isinstance(node.op, ast.Pow):
                if abs(right) > 100:
                    raise ValueError('Exponent too large')
                return left ** right

            raise ValueError('Invalid operator')

        if isinstance(node, ast.Call):

            if not isinstance(node.func, ast.Name):
                raise ValueError('Invalid function')

            name = node.func.id

            if name not in FUNCTIONS or node.keywords:
                raise ValueError('Unknown function')

            args = [evaluate(arg) for arg in node.args]

            return FUNCTIONS[name](*args)

        raise ValueError('Invalid expression')

    result = evaluate(tree)

    if isinstance(result, complex):
        raise ValueError('Invalid result')

    if not math.isfinite(float(result)):
        raise ValueError('Invalid result')

    return result


# =========================================================
# CALCULATOR WINDOW
# =========================================================

class Calculator:

    def __init__(s, source, plugin):

        s.plugin = plugin
        s.expression_value = ''
        s.last_answer = 0
        s.just_calculated = False

        s.w = AR.cw(
            source=source,
            size=(260, 350),
            color=(0.96, 0.96, 0.96)
        )

        # Header
        tw(
            parent=s.w,
            text='SCIENTIFIC CALCULATOR',
            position=(130, 320),
            scale=0.65,
            h_align='center',
            color=(0.12, 0.12, 0.12)
        )

        # Close
        AR.button(
            parent=s.w,
            label='X',
            size=(25, 25),
            position=(225, 310),
            color=(0.75, 0.2, 0.2),
            on_activate_call=Call(close_window, s.w)
        )

        # Display background
        cw(
            parent=s.w,
            size=(238, 62),
            position=(11, 245),
            color=(0.84, 0.88, 0.91),
            background=True
        )

        s.expression = tw(
            parent=s.w,
            text='',
            position=(20, 286),
            size=(220, 16),
            scale=0.45,
            h_align='right',
            color=(0.25, 0.3, 0.35),
            maxwidth=215
        )

        s.display = tw(
            parent=s.w,
            text='0',
            position=(20, 257),
            size=(220, 28),
            scale=0.95,
            h_align='right',
            color=(0.05, 0.05, 0.05),
            maxwidth=215
        )

        # Move button
        AR.button(
            parent=s.w,
            label='Move Button',
            size=(110, 25),
            position=(15, 210),
            color=(0.2, 0.48, 0.78),
            text_scale=0.65,
            on_activate_call=Call(s.open_position_editor)
        )

        AR.button(
            parent=s.w,
            label='Clear',
            size=(110, 25),
            position=(135, 210),
            color=(0.7, 0.25, 0.25),
            text_scale=0.65,
            on_activate_call=Call(s.clear)
        )

        # Calculator buttons
        rows = [
            ['AC', 'DEL', '(', ')', '÷', '×'],
            ['sin', 'cos', 'tan', '√', '^', '-'],
            ['7', '8', '9', 'mod', '+/-', '+'],
            ['4', '5', '6', 'log', 'ln', 'pi'],
            ['1', '2', '3', 'x²', 'n!', '='],
            ['0', '.', 'Ans', 'e', '1/x', '%'],
        ]

        start_x = 10
        start_y = 178

        button_width = 37
        button_height = 23
        gap_x = 3
        gap_y = 5

        for row_index, row in enumerate(rows):

            for col_index, label in enumerate(row):

                x = start_x + col_index * (button_width + gap_x)
                y = start_y - row_index * (button_height + gap_y)

                AR.button(
                    parent=s.w,
                    label=label,
                    size=(button_width, button_height),
                    position=(x, y),
                    color=s.get_color(label),
                    text_scale=0.55,
                    on_activate_call=Call(s.press, label)
                )

        gs('swish').play()

    def get_color(s, label):

        if label == '=':
            return (0.12, 0.65, 0.32)

        if label in ('AC', 'DEL'):
            return (0.75, 0.22, 0.22)

        if label in ('+', '-', '×', '÷', '^', 'mod', '%'):
            return (0.88, 0.52, 0.16)

        if label in (
            'sin', 'cos', 'tan', '√',
            'log', 'ln', 'pi', 'e',
            'Ans', 'n!', '1/x', 'x²'
        ):
            return (0.22, 0.43, 0.72)

        return (0.30, 0.34, 0.39)

    def update_display(s):

        text = s.expression_value if s.expression_value else '0'

        try:
            tw(s.display, text=text[-35:])
        except Exception:
            pass

    def update_expression(s, text):

        try:
            tw(s.expression, text=text[-45:])
        except Exception:
            pass

    def press(s, value):

        if value == 'AC':
            s.clear()
            return

        if value == 'DEL':
            s.expression_value = s.expression_value[:-1]
            s.update_display()
            return

        if value == '=':
            s.calculate()
            return

        if value == 'Ans':
            s.expression_value += str(s.last_answer)

        elif value == 'pi':
            s.expression_value += 'pi'

        elif value == 'e':
            s.expression_value += 'e'

        elif value in ('sin', 'cos', 'tan', 'log', 'ln'):
            s.expression_value += value + '('

        elif value == '√':
            s.expression_value += 'sqrt('

        elif value == 'n!':
            s.expression_value += 'factorial('

        elif value == 'mod':
            s.expression_value += '%'

        elif value == '×':
            s.expression_value += '*'

        elif value == '÷':
            s.expression_value += '/'

        elif value == '^':
            s.expression_value += '**'

        elif value == 'x²':
            s.expression_value += '**2'

        elif value == '1/x':
            if self_has_expression(s):
                s.expression_value = '1/(' + s.expression_value + ')'

        elif value == '%':
            s.expression_value += '/100'

        elif value == '+/-':

            try:
                number = float(s.expression_value)

                if s.expression_value.startswith('-'):
                    s.expression_value = s.expression_value[1:]
                else:
                    s.expression_value = '-' + s.expression_value

            except Exception:
                s.expression_value += '*(-1)'

        else:
            if s.just_calculated and value in '0123456789.':
                s.expression_value = ''

            s.expression_value += value

        s.just_calculated = False
        s.update_display()
        gs('click01').play()

    def calculate(s):

        if not s.expression_value:
            return

        try:
            old_expression = s.expression_value
            result = safe_calculate(old_expression)

            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)

            s.last_answer = result
            s.expression_value = str(result)
            s.just_calculated = True

            s.update_expression(old_expression + ' =')
            s.update_display()

            gs('dingSmallHigh').play()

        except Exception:
            s.expression_value = 'Error'
            s.update_display()
            gs('error').play()

    def clear(s):

        s.expression_value = ''
        s.just_calculated = False

        s.update_display()
        s.update_expression('')

        gs('swish').play()

    def open_position_editor(s):
        MoveButtonWindow(s.w, s.plugin)


def self_has_expression(calculator):
    return bool(calculator.expression_value)


# =========================================================
# MOVE CALCULATOR BUTTON
# =========================================================

class MoveButtonWindow:

    def __init__(s, source, plugin):

        s.plugin = plugin
        s.step = 5

        button = plugin.calc_button

        try:
            pos = button.get_position()
            s.x = float(pos[0])
            s.y = float(pos[1])
        except Exception:
            s.x = 0.0
            s.y = 0.0

        try:
            parent = button.get_parent()
            size = parent.get_size()
            s.parent_w = float(size[0])
            s.parent_h = float(size[1])
        except Exception:
            s.parent_w = 500.0
            s.parent_h = 600.0

        s.w = AR.cw(
            source=source,
            size=(290, 250),
            color=(0.96, 0.96, 0.96)
        )

        tw(
            parent=s.w,
            text='Move Calculator Button',
            position=(145, 215),
            scale=0.7,
            h_align='center',
            color=(0.1, 0.1, 0.1)
        )

        AR.button(
            parent=s.w,
            label='X',
            size=(25, 25),
            position=(255, 215),
            color=(0.75, 0.2, 0.2),
            on_activate_call=Call(close_window, s.w)
        )

        s.position_text = tw(
            parent=s.w,
            text='',
            position=(145, 180),
            scale=0.65,
            h_align='center',
            color=(0.15, 0.3, 0.55)
        )

        AR.button(
            parent=s.w,
            label='UP',
            size=(65, 38),
            position=(112, 125),
            color=(0.25, 0.5, 0.8),
            on_activate_call=Call(s.move_up)
        )

        AR.button(
            parent=s.w,
            label='LEFT',
            size=(65, 38),
            position=(35, 75),
            color=(0.25, 0.5, 0.8),
            on_activate_call=Call(s.move_left)
        )

        AR.button(
            parent=s.w,
            label='RIGHT',
            size=(65, 38),
            position=(195, 75),
            color=(0.25, 0.5, 0.8),
            on_activate_call=Call(s.move_right)
        )

        AR.button(
            parent=s.w,
            label='DOWN',
            size=(65, 38),
            position=(112, 25),
            color=(0.25, 0.5, 0.8),
            on_activate_call=Call(s.move_down)
        )

        AR.button(
            parent=s.w,
            label='Reset',
            size=(75, 27),
            position=(205, 15),
            color=(0.75, 0.3, 0.2),
            on_activate_call=Call(s.reset)
        )

        s.update_text()
        gs('swish').play()

    def update_text(s):
        tw(
            s.position_text,
            text=f'X: {int(s.x)}    Y: {int(s.y)}'
        )

    def apply_position(s):

        max_x = max(0, s.parent_w - BUTTON_WIDTH)
        max_y = max(0, s.parent_h - BUTTON_HEIGHT)

        s.x = max(0, min(s.x, max_x))
        s.y = max(0, min(s.y, max_y))

        try:
            bw(
                s.plugin.calc_button,
                position=(s.x, s.y)
            )

            save_button_position(s.x, s.y)

            s.update_text()
            gs('click01').play()

        except Exception as exc:
            print('Calculator position error:', exc)

    def move_up(s):
        s.y += s.step
        s.apply_position()

    def move_down(s):
        s.y -= s.step
        s.apply_position()

    def move_left(s):
        s.x -= s.step
        s.apply_position()

    def move_right(s):
        s.x += s.step
        s.apply_position()

    def reset(s):

        s.x = s.parent_w - BUTTON_WIDTH - 15
        s.y = s.parent_h - BUTTON_HEIGHT - 125

        s.apply_position()

        bui.screenmessage(
            'Calculator position reset',
            color=(0, 1, 1)
        )


# =========================================================
# PLUGIN
# =========================================================

# ba_meta require api 9
# ba_meta export babase.Plugin

class CalculatorPlugin(Plugin):

    def __init__(s):

        s.calc_button = None
        s.party_window = None
        s.calculator_window = None

        from bauiv1lib import party

        if getattr(party.PartyWindow, '_mah_calc_patch', False):
            return

        original_init = party.PartyWindow.__init__

        def patched_init(window, *args, **kwargs):

            result = original_init(window, *args, **kwargs)

            s.party_window = window

            default_x = window._width - BUTTON_WIDTH - 15
            default_y = window._height - BUTTON_HEIGHT - 125

            x, y = get_button_position(default_x, default_y)

            max_x = max(0, window._width - BUTTON_WIDTH)
            max_y = max(0, window._height - BUTTON_HEIGHT)

            x = max(0, min(x, max_x))
            y = max(0, min(y, max_y))

            s.calc_button = AR.button(
                parent=window._root_widget,
                label='Calculator',
                size=(BUTTON_WIDTH, BUTTON_HEIGHT),
                position=(x, y),
                color=(0.2, 0.48, 0.78),
                text_scale=0.65,
                on_activate_call=Call(s.open_calculator, window)
            )

            return result

        party.PartyWindow.__init__ = patched_init
        party.PartyWindow._mah_calc_patch = True

    def open_calculator(s, party_window):

        try:
            if s.calculator_window is not None:
                close_window(s.calculator_window.w)

            s.calculator_window = Calculator(
                party_window,
                s
            )

        except Exception as exc:
            print('Calculator open error:', exc)
            bui.screenmessage(
                'Calculator error',
                color=(1, 0, 0)
            )
