
# ba_meta require api 9

from __future__ import annotations

import ast
import math
import logging

import babase
import bauiv1 as bui
import bauiv1lib.party as party


# =========================================================
# Calculator Plugin - Ballistica API 9
# =========================================================

_LOG = logging.getLogger(__name__)

_ORIGINAL_PARTY_INIT = None
_CALCULATOR_WINDOW = None
_POSITION_INDEX = 0

POSITIONS = (
    "RIGHT",
    "RIGHT_UP",
    "RIGHT_DOWN",
    "LEFT",
    "LEFT_UP",
    "LEFT_DOWN",
)

POSITION_NAMES = (
    "Right Center",
    "Right Top",
    "Right Bottom",
    "Left Center",
    "Left Top",
    "Left Bottom",
)


def _load_position():
    global _POSITION_INDEX
    try:
        value = int(bui.app.config.get("CalculatorButtonPosition", 0))
        _POSITION_INDEX = value % len(POSITIONS)
    except Exception:
        _POSITION_INDEX = 0


def _save_position():
    try:
        bui.app.config["CalculatorButtonPosition"] = _POSITION_INDEX
        bui.app.config.commit()
    except Exception:
        _LOG.exception("Could not save calculator button position.")


def _button_position(window):
    width = window._width
    height = window._height

    x_right = width - 112
    x_left = 22

    positions = (
        (x_right, height * 0.48),
        (x_right, height - 155),
        (x_right, 95),
        (x_left, height * 0.48),
        (x_left, height - 155),
        (x_left, 95),
    )

    return positions[_POSITION_INDEX]


def _move_button(window):
    global _POSITION_INDEX

    _POSITION_INDEX = (_POSITION_INDEX + 1) % len(POSITIONS)
    _save_position()

    try:
        if window._calculator_button:
            bui.buttonwidget(
                edit=window._calculator_button,
                position=_button_position(window),
            )
    except Exception:
        _LOG.exception("Could not move calculator button.")


# =========================================================
# Safe mathematical expression evaluator
# =========================================================

FUNCTIONS = {
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "asin": lambda x: math.degrees(math.asin(x)),
    "acos": lambda x: math.degrees(math.acos(x)),
    "atan": lambda x: math.degrees(math.atan(x)),
    "sqrt": math.sqrt,
    "log": math.log10,
    "ln": math.log,
    "abs": abs,
    "floor": math.floor,
    "ceil": math.ceil,
    "round": round,
}

CONSTANTS = {
    "pi": math.pi,
    "e": math.e,
}


def calculate_expression(expression):
    expression = (
        expression
        .replace("×", "*")
        .replace("÷", "/")
        .replace("^", "**")
    )

    tree = ast.parse(expression, mode="eval")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError("Invalid value")

        if isinstance(node, ast.Name):
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError("Unknown name")

        if isinstance(node, ast.UnaryOp):
            value = evaluate(node.operand)

            if isinstance(node.op, ast.UAdd):
                return +value
            if isinstance(node.op, ast.USub):
                return -value

            raise ValueError("Invalid operator")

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
            if isinstance(node.op, ast.Pow):
                if abs(right) > 100:
                    raise ValueError("Exponent too large")
                return left ** right
            if isinstance(node.op, ast.Mod):
                return left % right

            raise ValueError("Invalid operator")

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function")

            name = node.func.id
            if name not in FUNCTIONS:
                raise ValueError("Unknown function")

            args = [evaluate(arg) for arg in node.args]
            return FUNCTIONS[name](*args)

        raise ValueError("Invalid expression")

    result = evaluate(tree)

    if isinstance(result, complex):
        raise ValueError("Complex results are not supported")

    if not math.isfinite(float(result)):
        raise ValueError("Invalid result")

    return result


# =========================================================
# Calculator Window
# =========================================================

class CalculatorWindow(bui.Window):

    def __init__(self, party_window):
        self.party_window = party_window
        self.expression = ""
        self.last_answer = 0
        self.display_widget = None

        # Fit the calculator inside the available screen.
        safe_width, safe_height = bui.get_virtual_safe_area_size()

        self.width = 350
        self.height = 465

        self.scale = min(
            1.0,
            safe_width / (self.width + 30),
            safe_height / (self.height + 30),
        )

        root = bui.containerwidget(
            parent=bui.get_special_widget("overlay_stack"),
            size=(self.width, self.height),
            scale=self.scale,
            background=True,
            color=(0.96, 0.96, 0.96),
            transition="in_scale",
            on_cancel_call=self.close,
        )

        super().__init__(root_widget=root)

        self._root_widget = root
        self._build_ui()

    def close(self):
        try:
            if self._root_widget:
                bui.containerwidget(
                    edit=self._root_widget,
                    transition="out_scale",
                )
        except Exception:
            pass

    def _build_ui(self):

        # Header
        bui.textwidget(
            parent=self._root_widget,
            position=(15, 420),
            size=(320, 28),
            text="SCIENTIFIC CALCULATOR",
            color=(0.12, 0.12, 0.12),
            scale=0.85,
            h_align="center",
            v_align="center",
        )

        # Display background
        bui.containerwidget(
            parent=self._root_widget,
            position=(15, 350),
            size=(320, 58),
            background=True,
            color=(0.88, 0.91, 0.94),
        )

        self.display_widget = bui.textwidget(
            parent=self._root_widget,
            position=(25, 362),
            size=(300, 34),
            text="0",
            color=(0.05, 0.05, 0.05),
            scale=1.15,
            h_align="right",
            v_align="center",
            maxwidth=290,
        )

        # Move button
        bui.buttonwidget(
            parent=self._root_widget,
            position=(15, 312),
            size=(150, 32),
            label="Move Button",
            text_scale=0.65,
            color=(0.25, 0.55, 0.85),
            textcolor=(1, 1, 1),
            on_activate_call=bui.CallStrict(
                self._move_calculator_button
            ),
        )

        bui.buttonwidget(
            parent=self._root_widget,
            position=(185, 312),
            size=(150, 32),
            label="Close",
            text_scale=0.7,
            color=(0.8, 0.25, 0.25),
            textcolor=(1, 1, 1),
            on_activate_call=self.close,
        )

        # Calculator buttons
        rows = [
            ["sin", "cos", "tan", "÷"],
            ["7", "8", "9", "×"],
            ["4", "5", "6", "-"],
            ["1", "2", "3", "+"],
            ["0", ".", "=", "^"],
            ["sqrt", "log", "ln", "%"],
            ["(", ")", "pi", "e"],
            ["C", "DEL", "Ans", "mod"],
        ]

        button_width = 76
        button_height = 36
        gap_x = 7
        gap_y = 5

        start_x = 15
        start_y = 267

        for row_index, row in enumerate(rows):
            for col_index, label in enumerate(row):

                x = start_x + col_index * (button_width + gap_x)
                y = start_y - row_index * (button_height + gap_y)

                color = self._button_color(label)

                bui.buttonwidget(
                    parent=self._root_widget,
                    position=(x, y),
                    size=(button_width, button_height),
                    label=label,
                    text_scale=0.75,
                    color=color,
                    textcolor=(1, 1, 1),
                    button_type="square",
                    on_activate_call=bui.CallStrict(
                        self._press, label
                    ),
                )

    def _button_color(self, label):

        if label == "=":
            return (0.12, 0.65, 0.35)

        if label in ("C", "DEL"):
            return (0.82, 0.25, 0.25)

        if label in ("+", "-", "×", "÷", "^", "mod", "%"):
            return (0.95, 0.58, 0.18)

        if label in (
            "sin", "cos", "tan", "sqrt",
            "log", "ln", "pi", "e", "Ans"
        ):
            return (0.25, 0.48, 0.78)

        return (0.30, 0.33, 0.38)

    def _update_display(self):
        text = self.expression if self.expression else "0"

        bui.textwidget(
            edit=self.display_widget,
            text=text[-35:],
        )

    def _press(self, value):

        if value == "C":
            self.expression = ""

        elif value == "DEL":
            self.expression = self.expression[:-1]

        elif value == "Ans":
            self.expression += str(self.last_answer)

        elif value == "=":
            self._calculate()
            return

        elif value == "mod":
            self.expression += "%"

        elif value == "%":
            # Convert the current number to a percentage.
            self.expression += "/100"

        elif value in ("sin", "cos", "tan", "sqrt", "log", "ln"):
            self.expression += value + "("

        elif value == "pi":
            self.expression += "pi"

        elif value == "e":
            self.expression += "e"

        else:
            self.expression += value

        self._update_display()

    def _calculate(self):

        if not self.expression:
            return

        try:
            result = calculate_expression(self.expression)

            if isinstance(result, float):
                if result.is_integer():
                    result = int(result)
                else:
                    result = round(result, 10)

            self.last_answer = result
            self.expression = str(result)

            self._update_display()

        except ZeroDivisionError:
            self.expression = "Error: division by zero"
            self._update_display()

        except Exception:
            self.expression = "Error"
            self._update_display()

    def _move_calculator_button(self):

        try:
            _move_button(self.party_window)
        except Exception:
            _LOG.exception("Could not move calculator button.")


# =========================================================
# Open Calculator
# =========================================================

def _open_calculator(party_window):

    global _CALCULATOR_WINDOW

    try:
        if _CALCULATOR_WINDOW is not None:
            try:
                if _CALCULATOR_WINDOW._root_widget:
                    _CALCULATOR_WINDOW.close()
            except Exception:
                pass

        _CALCULATOR_WINDOW = CalculatorWindow(party_window)

    except Exception:
        _LOG.exception("Could not open calculator.")
        bui.screenmessage(
            "Calculator could not be opened.",
            color=(1, 0.2, 0.2),
        )


# =========================================================
# Plugin
# =========================================================

class CalculatorPlugin(babase.Plugin):

    def on_app_running(self):

        global _ORIGINAL_PARTY_INIT

        _load_position()

        if getattr(party.PartyWindow, "_calculator_patch", False):
            return

        _ORIGINAL_PARTY_INIT = party.PartyWindow.__init__

        original_init = _ORIGINAL_PARTY_INIT

        def patched_init(window, *args, **kwargs):

            original_init(window, *args, **kwargs)

            try:
                window._calculator_button = bui.buttonwidget(
                    parent=window._root_widget,
                    position=_button_position(window),
                    size=(82, 38),
                    label="Calculator",
                    text_scale=0.65,
                    color=(0.18, 0.48, 0.78),
                    textcolor=(1, 1, 1),
                    button_type="square",
                    on_activate_call=bui.CallStrict(
                        _open_calculator, window
                    ),
                )

            except Exception:
                _LOG.exception(
                    "Could not create calculator button."
                )

        party.PartyWindow.__init__ = patched_init
        party.PartyWindow._calculator_patch = True

    def on_app_shutdown(self):

        global _ORIGINAL_PARTY_INIT

        try:
            if _ORIGINAL_PARTY_INIT is not None:
                party.PartyWindow.__init__ = _ORIGINAL_PARTY_INIT
                party.PartyWindow._calculator_patch = False
        except Exception:
            _LOG.exception("Could not restore PartyWindow.")

        _ORIGINAL_PARTY_INIT = None
