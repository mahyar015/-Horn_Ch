
# ba_meta require api 9
# ba_meta export babase.Plugin

from babase import Plugin, Call
import bauiv1 as bui
import math
import ast
import operator


# =========================================================
# Calculator - By Mahyar
# Standalone Ballistica API 9 Plugin
# =========================================================

class SafeCalculator:
    """Safe mathematical expression evaluator."""

    OPERATORS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.FloorDiv: operator.floordiv,
    }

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
        'round': round,
        'fact': math.factorial,
    }

    CONSTANTS = {
        'pi': math.pi,
        'e': math.e,
    }

    @classmethod
    def evaluate(cls, expression):
        expression = str(expression).strip()

        if not expression or len(expression) > 180:
            raise ValueError('Invalid expression')

        expression = expression.replace('×', '*')
        expression = expression.replace('÷', '/')
        expression = expression.replace('^', '**')
        expression = expression.replace('π', 'pi')

        tree = ast.parse(expression, mode='eval')
        result = cls._evaluate_node(tree.body)

        if isinstance(result, bool):
            raise ValueError('Invalid result')

        result = float(result)

        if not math.isfinite(result):
            raise ValueError('Invalid result')

        if abs(result) > 1e100:
            raise ValueError('Result too large')

        if result.is_integer():
            return str(int(result))

        return str(round(result, 10))

    @classmethod
    def _evaluate_node(cls, node):

        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)):
                return node.value
            raise ValueError('Invalid value')

        if isinstance(node, ast.Name):
            if node.id in cls.CONSTANTS:
                return cls.CONSTANTS[node.id]
            raise ValueError('Unknown constant')

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in cls.OPERATORS:
                raise ValueError('Invalid operator')

            left = cls._evaluate_node(node.left)
            right = cls._evaluate_node(node.right)

            if op_type == ast.Pow and abs(right) > 1000:
                raise ValueError('Exponent too large')

            if op_type == ast.Div and right == 0:
                raise ZeroDivisionError()

            return cls.OPERATORS[op_type](left, right)

        if isinstance(node, ast.UnaryOp):
            value = cls._evaluate_node(node.operand)

            if isinstance(node.op, ast.UAdd):
                return value

            if isinstance(node.op, ast.USub):
                return -value

            raise ValueError('Invalid operation')

        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError('Invalid function')

            name = node.func.id

            if name not in cls.FUNCTIONS:
                raise ValueError('Unknown function')

            if node.keywords or len(node.args) != 1:
                raise ValueError('Invalid arguments')

            value = cls._evaluate_node(node.args[0])

            if name == 'fact':
                if value < 0 or value > 170 or int(value) != value:
                    raise ValueError('Invalid factorial')

            return cls.FUNCTIONS[name](value)

        raise ValueError('Invalid expression')


# =========================================================
# Calculator Window
# =========================================================

class CalculatorWindow:

    def __init__(self, source=None):

        self.w = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(390, 540),
            scale=1.0,
            transition='in_scale',
            color=(0.96, 0.97, 0.99),
            stack_offset=(0, 0)
        )

        self.expression = ''
        self.answer = '0'
        self.last_answer = '0'
        self.memory = 0.0
        self.just_calculated = False

        self.display_widget = None
        self.expression_widget = None

        self.create_interface()

        try:
            bui.getsound('swish').play()
        except Exception:
            pass

    # -----------------------------------------------------

    def create_interface(self):

        # Header
        bui.textwidget(
            parent=self.w,
            text='CALCULATOR',
            position=(195, 505),
            size=(300, 30),
            scale=0.9,
            color=(0.12, 0.16, 0.23),
            h_align='center',
            v_align='center'
        )

        bui.textwidget(
            parent=self.w,
            text='SCIENTIFIC CALCULATOR',
            position=(195, 484),
            size=(300, 18),
            scale=0.38,
            color=(0.48, 0.52, 0.60),
            h_align='center'
        )

        # Close
        bui.buttonwidget(
            parent=self.w,
            position=(350, 497),
            size=(25, 25),
            label='X',
            color=(0.90, 0.25, 0.30),
            textcolor=(1, 1, 1),
            button_type='square',
            on_activate_call=Call(self.close)
        )

        # Display panel
        bui.containerwidget(
            parent=self.w,
            size=(350, 105),
            position=(20, 365),
            color=(0.91, 0.93, 0.96),
            background=True
        )

        self.expression_widget = bui.textwidget(
            parent=self.w,
            text='',
            position=(35, 430),
            size=(320, 22),
            scale=0.55,
            color=(0.38, 0.43, 0.52),
            h_align='right',
            v_align='center'
        )

        self.display_widget = bui.textwidget(
            parent=self.w,
            text='0',
            position=(35, 382),
            size=(320, 42),
            scale=1.25,
            color=(0.08, 0.12, 0.19),
            h_align='right',
            v_align='center',
            maxwidth=320
        )

        # Memory buttons
        memory_buttons = [
            ('MC', self.memory_clear, (0.50, 0.54, 0.62)),
            ('MR', self.memory_recall, (0.34, 0.48, 0.70)),
            ('M+', self.memory_add, (0.34, 0.62, 0.53)),
            ('M-', self.memory_subtract, (0.75, 0.48, 0.34)),
            ('Ans', self.answer_button, (0.48, 0.40, 0.70)),
            ('Copy', self.copy_result, (0.25, 0.58, 0.72)),
        ]

        x_positions = [18, 78, 138, 198, 258, 318]

        for index, item in enumerate(memory_buttons):
            label, callback, color = item

            self.make_button(
                label,
                x_positions[index],
                326,
                54,
                29,
                callback,
                color
            )

        # Main calculator buttons
        rows = [
            [
                ('AC', 'clear', (0.88, 0.28, 0.32)),
                ('DEL', 'delete', (0.87, 0.43, 0.25)),
                ('(', '(', (0.35, 0.52, 0.70)),
                (')', ')', (0.35, 0.52, 0.70)),
                ('%', '%', (0.45, 0.48, 0.66)),
                ('÷', '/', (0.96, 0.62, 0.22)),
            ],
            [
                ('sin', 'sin(', (0.42, 0.57, 0.76)),
                ('cos', 'cos(', (0.42, 0.57, 0.76)),
                ('tan', 'tan(', (0.42, 0.57, 0.76)),
                ('√', 'sqrt(', (0.42, 0.57, 0.76)),
                ('x²', '**2', (0.42, 0.57, 0.76)),
                ('×', '*', (0.96, 0.62, 0.22)),
            ],
            [
                ('7', '7', (0.91, 0.93, 0.96)),
                ('8', '8', (0.91, 0.93, 0.96)),
                ('9', '9', (0.91, 0.93, 0.96)),
                ('^', '^', (0.42, 0.57, 0.76)),
                ('π', 'pi', (0.48, 0.40, 0.70)),
                ('−', '-', (0.96, 0.62, 0.22)),
            ],
            [
                ('4', '4', (0.91, 0.93, 0.96)),
                ('5', '5', (0.91, 0.93, 0.96)),
                ('6', '6', (0.91, 0.93, 0.96)),
                ('log', 'log(', (0.42, 0.57, 0.76)),
                ('ln', 'ln(', (0.42, 0.57, 0.76)),
                ('+', '+', (0.96, 0.62, 0.22)),
            ],
            [
                ('1', '1', (0.91, 0.93, 0.96)),
                ('2', '2', (0.91, 0.93, 0.96)),
                ('3', '3', (0.91, 0.93, 0.96)),
                ('e', 'e', (0.48, 0.40, 0.70)),
                ('n!', 'factorial', (0.42, 0.57, 0.76)),
                ('=', 'equals', (0.12, 0.68, 0.43)),
            ],
            [
                ('0', '0', (0.91, 0.93, 0.96)),
                ('.', '.', (0.91, 0.93, 0.96)),
                ('±', 'sign', (0.42, 0.57, 0.76)),
                ('Ans', 'ans', (0.48, 0.40, 0.70)),
                ('⌫', 'delete', (0.87, 0.43, 0.25)),
                ('=', 'equals', (0.12, 0.68, 0.43)),
            ],
        ]

        start_y = 278
        row_gap = 47

        for row_index, row in enumerate(rows):

            y = start_y - row_index * row_gap

            for col_index, item in enumerate(row):

                label, action, color = item

                x = 18 + col_index * 60

                if label == '0':
                    width = 54
                else:
                    width = 54

                self.make_button(
                    label,
                    x,
                    y,
                    width,
                    40,
                    Call(self.handle_button, action),
                    color,
                    dark_text=(color[0] > 0.8 and color[1] > 0.8)
                )

        bui.textwidget(
            parent=self.w,
            text='MAHYAR CALCULATOR',
            position=(195, 13),
            size=(300, 18),
            scale=0.35,
            color=(0.60, 0.63, 0.69),
            h_align='center'
        )

    # -----------------------------------------------------

    def make_button(
        self,
        label,
        x,
        y,
        width,
        height,
        callback,
        color,
        dark_text=False
    ):

        text_color = (
            (0.12, 0.15, 0.20)
            if dark_text
            else (1, 1, 1)
        )

        return bui.buttonwidget(
            parent=self.w,
            position=(x, y),
            size=(width, height),
            label=label,
            color=color,
            textcolor=text_color,
            text_scale=0.65,
            button_type='square',
            on_activate_call=callback
        )

    # -----------------------------------------------------

    def handle_button(self, action):

        try:

            if action == 'clear':
                self.expression = ''
                self.answer = '0'
                self.just_calculated = False

            elif action == 'delete':
                self.expression = self.expression[:-1]

            elif action == 'equals':
                self.calculate()
                return

            elif action == 'factorial':
                self.calculate_factorial()
                return

            elif action == 'sign':
                if self.expression.startswith('-'):
                    self.expression = self.expression[1:]
                else:
                    self.expression = '-' + self.expression

            elif action == 'ans':
                self.expression += self.last_answer

            elif action == '**2':
                self.expression += '**2'

            elif action == '%':
                self.expression += '/100'

            elif action == 'pi':
                self.expression += 'pi'

            else:
                if self.just_calculated:
                    if action in ('+', '-', '*', '/', '^', '%'):
                        self.just_calculated = False
                    else:
                        self.expression = ''
                        self.just_calculated = False

                self.expression += action

            self.update_display()
            self.play_click()

        except Exception as exc:
            print('Calculator button error:', exc)

    # -----------------------------------------------------

    def calculate(self):

        try:

            if not self.expression.strip():
                return

            result = SafeCalculator.evaluate(self.expression)

            self.answer = result
            self.last_answer = result
            self.expression_widget_update(
                self.expression + ' ='
            )

            self.expression = result
            self.just_calculated = True

            self.update_display()
            self.play_success()

        except ZeroDivisionError:
            self.show_error('Cannot divide by zero')

        except Exception as exc:
            print('Calculation error:', exc)
            self.show_error('Invalid expression')

    # -----------------------------------------------------

    def calculate_factorial(self):

        try:

            if not self.expression.strip():
                return

            value = float(
                SafeCalculator.evaluate(self.expression)
            )

            if value < 0 or value > 170 or int(value) != value:
                raise ValueError()

            result = str(math.factorial(int(value)))

            self.expression_widget_update(
                self.expression + '!'
            )

            self.expression = result
            self.answer = result
            self.last_answer = result
            self.just_calculated = True

            self.update_display()
            self.play_success()

        except Exception:
            self.show_error('Invalid factorial')

    # -----------------------------------------------------

    def update_display(self):

        try:

            if self.display_widget and self.display_widget.exists():

                text = self.expression if self.expression else '0'

                bui.textwidget(
                    edit=self.display_widget,
                    text=text,
                    color=(0.08, 0.12, 0.19)
                )

        except Exception:
            pass

    # -----------------------------------------------------

    def expression_widget_update(self, value):

        try:

            if self.expression_widget and self.expression_widget.exists():

                bui.textwidget(
                    edit=self.expression_widget,
                    text=str(value)
                )

        except Exception:
            pass

    # -----------------------------------------------------

    def show_error(self, message):

        self.expression_widget_update(message)

        try:
            bui.getsound('error').play()
        except Exception:
            pass

    # -----------------------------------------------------

    def memory_clear(self):

        self.memory = 0.0
        self.show_message('Memory cleared')

    def memory_recall(self):

        self.expression += str(self.memory)
        self.update_display()

    def memory_add(self):

        try:
            self.memory += float(
                SafeCalculator.evaluate(self.expression)
            )
            self.show_message('Memory updated')
        except Exception:
            self.show_error('Invalid value')

    def memory_subtract(self):

        try:
            self.memory -= float(
                SafeCalculator.evaluate(self.expression)
            )
            self.show_message('Memory updated')
        except Exception:
            self.show_error('Invalid value')

    # -----------------------------------------------------

    def answer_button(self):

        self.expression += self.last_answer
        self.update_display()

    # -----------------------------------------------------

    def copy_result(self):

        try:

            result = (
                self.answer
                if self.answer != '0'
                else self.expression
            )

            bui.clipboard_set_text(str(result))
            self.show_message('Copied!')

        except Exception:
            self.show_message('Clipboard unavailable')

    # -----------------------------------------------------

    def show_message(self, message):

        try:
            bui.screenmessage(
                message,
                color=(0.2, 0.8, 0.4)
            )
        except Exception:
            pass

    # -----------------------------------------------------

    def play_click(self):

        try:
            bui.getsound('click01').play()
        except Exception:
            pass

    def play_success(self):

        try:
            bui.getsound('dingSmallHigh').play()
        except Exception:
            pass

    # -----------------------------------------------------

    def close(self):

        try:
            bui.getsound('swish').play()
        except Exception:
            pass

        try:
            bui.containerwidget(
                edit=self.w,
                transition='out_scale'
            )
        except Exception:
            pass


# =========================================================
# Plugin
# =========================================================

class MahyarCalculatorPlugin(Plugin):

    def __init__(self):

        self.original_party_init = None

        try:

            from bauiv1lib import party

            self.party_module = party
            self.original_party_init = party.PartyWindow.__init__

            plugin = self

            def new_party_init(window, *args, **kwargs):

                result = plugin.original_party_init(
                    window,
                    *args,
                    **kwargs
                )

                try:
                    plugin.add_calculator_button(window)
                except Exception as exc:
                    print('Calculator button error:', exc)

                return result

            party.PartyWindow.__init__ = new_party_init

        except Exception as exc:
            print('Calculator plugin initialization error:', exc)

    # -----------------------------------------------------

    def add_calculator_button(self, window):

        # Default Mods button position:
        # x = width - 110
        # y = height - 155
        #
        # Calculator is placed directly ABOVE Mods.

        width = window._width
        height = window._height

        x = width - 110
        y = height - 122

        bui.buttonwidget(
            parent=window._root_widget,
            position=(x, y),
            size=(85, 25),
            label='Calculator',
            color=(0.16, 0.58, 0.82),
            textcolor=(1, 1, 1),
            text_scale=0.65,
            button_type='square',
            on_activate_call=Call(
                self.open_calculator
            )
        )

    # -----------------------------------------------------

    def open_calculator(self):

        try:
            CalculatorWindow()
        except Exception as exc:

            print('Calculator opening error:', exc)

            try:
                bui.screenmessage(
                    'Calculator error!',
                    color=(1, 0.2, 0.2)
                )
            except Exception:
                pass

    # -----------------------------------------------------

    def on_app_shutdown(self):

        try:

            if self.original_party_init:

                self.party_module.PartyWindow.__init__ = (
                    self.original_party_init
                )

        except Exception:
            pass
