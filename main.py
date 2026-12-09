import json
import os
from kivy.app import App
from kivy.core.window import Window
from kivy.graphics import Color, Line, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UI_JSON_PATH = os.path.join(BASE_DIR, "calc_ui.json")

DEFAULT_UI = {
    "title": "Rabbit JSON Calc",
    "theme": {
        "bg_color": "#e6e8eb",
        "display_bg": "#ffffff",
        "display_border": "#8c939e",
        "text_color": "#1c1f24",
        "muted_text": "#4b525c",
        "num_btn_bg": "#ffffff",
        "num_btn_border": "#b4bac2",
        "op_btn_bg": "#cfd4dc",
        "op_btn_border": "#7d8590",
        "action_btn_bg": "#dde1e7",
        "action_btn_border": "#8c939e",
        "equal_btn_bg": "#bfc6d0",
        "equal_btn_border": "#68707a",
    },
    "rows": [
        [
            {"key": "C", "type": "action"},
            {"key": "⌫", "type": "action"},
            {"key": "%", "type": "op"},
            {"key": "/", "type": "op"},
        ],
        [
            {"key": "7", "type": "num"},
            {"key": "8", "type": "num"},
            {"key": "9", "type": "num"},
            {"key": "*", "type": "op"},
        ],
        [
            {"key": "4", "type": "num"},
            {"key": "5", "type": "num"},
            {"key": "6", "type": "num"},
            {"key": "-", "type": "op"},
        ],
        [
            {"key": "1", "type": "num"},
            {"key": "2", "type": "num"},
            {"key": "3", "type": "num"},
            {"key": "+", "type": "op"},
        ],
        [
            {"key": "0", "type": "num", "colspan": 2},
            {"key": ".", "type": "num"},
            {"key": "=", "type": "equal"},
        ],
    ],
}


def hex_to_rgba(hex_str: str, alpha: float = 1.0) -> list[float]:
    clean = (hex_str or "#e6e8eb").lstrip("#")
    if len(clean) != 6:
        clean = "e6e8eb"
    return [
        int(clean[0:2], 16) / 255.0,
        int(clean[2:4], 16) / 255.0,
        int(clean[4:6], 16) / 255.0,
        alpha,
    ]


def load_calc_ui(path: str) -> dict:
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            if isinstance(data, dict):
                return data
    return DEFAULT_UI


class SquareBox(BoxLayout):
    def __init__(self, fill_rgba, border_rgba, border_width=1.5, **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*fill_rgba)
            self._fill = Rectangle(pos=self.pos, size=self.size)
            Color(*border_rgba)
            self._border = Line(
                rectangle=(self.x, self.y, self.width, self.height),
                width=border_width,
            )
        self.bind(pos=self._sync, size=self._sync)

    def _sync(self, *_):
        self._fill.pos = self.pos
        self._fill.size = self.size
        self._border.rectangle = (self.x, self.y, self.width, self.height)


class SquareButton(Button):
    def __init__(self, fill_rgba, border_rgba, text_rgba, border_width=1.5, **kwargs):
        super().__init__(
            background_normal="",
            background_down="",
            background_color=[0, 0, 0, 0],
            color=text_rgba,
            bold=True,
            **kwargs,
        )
        self._base_fill = fill_rgba
        self._active_fill = [
            max(0.0, fill_rgba[0] - 0.10),
            max(0.0, fill_rgba[1] - 0.10),
            max(0.0, fill_rgba[2] - 0.10),
            1.0,
        ]
        with self.canvas.before:
            self._fill_color = Color(*self._base_fill)
            self._fill_rect = Rectangle(pos=self.pos, size=self.size)
            Color(*border_rgba)
            self._border_line = Line(
                rectangle=(self.x, self.y, self.width, self.height),
                width=border_width,
            )
        self.bind(pos=self._sync, size=self._sync, state=self._sync_state)

    def _sync(self, *_):
        self._fill_rect.pos = self.pos
        self._fill_rect.size = self.size
        self._border_line.rectangle = (self.x, self.y, self.width, self.height)

    def _sync_state(self, *args):
        state = args[1] if len(args) > 1 else self.state
        self._fill_color.rgba = self._active_fill if state == "down" else self._base_fill


class CalcWidget(BoxLayout):
    def __init__(self, ui_schema: dict, **kwargs):
        super().__init__(orientation="vertical", padding=10, spacing=8, **kwargs)
        self.ui_schema = ui_schema
        self.expr = ""

        theme = ui_schema.get("theme", {})
        bg_rgba = hex_to_rgba(theme.get("bg_color", "#e6e8eb"))
        display_rgba = hex_to_rgba(theme.get("display_bg", "#ffffff"))
        display_border = hex_to_rgba(theme.get("display_border", "#8c939e"))

        self.text_rgba = hex_to_rgba(theme.get("text_color", "#1c1f24"))
        self.muted_rgba = hex_to_rgba(theme.get("muted_text", "#4b525c"))

        self.palettes = {
            "num": (
                hex_to_rgba(theme.get("num_btn_bg", "#ffffff")),
                hex_to_rgba(theme.get("num_btn_border", "#b4bac2")),
            ),
            "op": (
                hex_to_rgba(theme.get("op_btn_bg", "#cfd4dc")),
                hex_to_rgba(theme.get("op_btn_border", "#7d8590")),
            ),
            "action": (
                hex_to_rgba(theme.get("action_btn_bg", "#dde1e7")),
                hex_to_rgba(theme.get("action_btn_border", "#8c939e")),
            ),
            "equal": (
                hex_to_rgba(theme.get("equal_btn_bg", "#bfc6d0")),
                hex_to_rgba(theme.get("equal_btn_border", "#68707a")),
            ),
        }

        with self.canvas.before:
            Color(*bg_rgba)
            self._bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._sync_bg, size=self._sync_bg)

        display_panel = SquareBox(
            fill_rgba=display_rgba,
            border_rgba=display_border,
            border_width=1.8,
            orientation="vertical",
            size_hint_y=None,
            height=116,
            padding=[12, 8],
            spacing=2,
        )
        self.history_label = Label(
            text="",
            color=self.muted_rgba,
            font_size="14sp",
            size_hint_y=None,
            height=22,
            halign="right",
            valign="middle",
        )
        self.history_label.bind(size=self._sync_label_size)

        self.display_label = Label(
            text="0",
            color=self.text_rgba,
            font_size="34sp",
            bold=True,
            halign="right",
            valign="middle",
        )
        self.display_label.bind(size=self._sync_label_size)

        display_panel.add_widget(self.history_label)
        display_panel.add_widget(self.display_label)
        self.add_widget(display_panel)

        rows = ui_schema.get("rows", DEFAULT_UI["rows"])
        cols_count = max(
            (sum(int(item.get("colspan", 1)) if isinstance(item, dict) else 1 for item in r) for r in rows),
            default=4,
        )
        grid = GridLayout(cols=cols_count, spacing=6)

        for row in rows:
            for item in row:
                if isinstance(item, dict):
                    key = str(item.get("key", ""))
                    btn_type = item.get("type", "num")
                    colspan = max(1, int(item.get("colspan", 1)))
                else:
                    key = str(item)
                    btn_type = self._infer_type(key)
                    colspan = 1

                if not key:
                    spacer = Label(text="")
                    spacer.colspan = colspan
                    grid.add_widget(spacer)
                    continue

                fill_rgba, border_rgba = self.palettes.get(btn_type, self.palettes["num"])
                btn = SquareButton(
                    text=key,
                    font_size="24sp",
                    fill_rgba=fill_rgba,
                    border_rgba=border_rgba,
                    text_rgba=self.text_rgba,
                    border_width=1.5,
                )
                btn.colspan = colspan
                btn.bind(on_release=lambda _, k=key: self.on_key_press(k))
                grid.add_widget(btn)

        self.add_widget(grid)

    def _sync_bg(self, *_):
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size

    def _sync_label_size(self, instance, value):
        instance.text_size = value

    @staticmethod
    def _infer_type(key: str) -> str:
        if key == "=":
            return "equal"
        if key in {"+", "-", "*", "/", "%"}:
            return "op"
        if key in {"C", "⌫"}:
            return "action"
        return "num"

    def on_key_press(self, key: str):
        if key == "C":
            self.expr = ""
            self.history_label.text = ""
            self.display_label.text = "0"
            return

        if key == "⌫":
            self.expr = self.expr[:-1]
            self.display_label.text = self.expr if self.expr else "0"
            return

        if key == "=":
            if not self.expr:
                return
            try:
                safe_expr = self.expr.replace("%", "*0.01")
                result = eval(safe_expr, {"__builtins__": {}}, {})
                if isinstance(result, float) and result.is_integer():
                    result = int(result)
                self.history_label.text = self.expr + " ="
                self.expr = str(result)
                self.display_label.text = self.expr
            except Exception:
                self.history_label.text = ""
                self.expr = ""
                self.display_label.text = "Ошибка"
            return

        if self.display_label.text == "Ошибка":
            self.expr = ""
            self.history_label.text = ""

        self.expr += key
        self.display_label.text = self.expr


class RabbitCalcApp(App):
    def build(self):
        schema = load_calc_ui(UI_JSON_PATH)
        self.title = schema.get("title", "Rabbit JSON Calc")
        Window.clearcolor = hex_to_rgba(schema.get("theme", {}).get("bg_color", "#e6e8eb"))
        return CalcWidget(schema)


if __name__ == "__main__":
    RabbitCalcApp().run()

