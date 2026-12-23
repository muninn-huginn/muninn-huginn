"""A terminal screen as SVG: every mark is a character on a fixed grid, and motion only switches characters on and off."""
import base64
from html import escape
from pathlib import Path

FONT = base64.b64encode((Path(__file__).parent / "font.woff2").read_bytes()).decode()
COLORS = {"ground": "#0b0f12", "deep": "#26353b", "slate": "#567079", "mist": "#93a8af", "gold": "#e4b96d", "glow": "#ffe2a8"}


class Screen:
    def __init__(self, width, height, title):
        self.width, self.height, self.title = width, height, title
        self.css, self.body, self.timings = [], [], {}

    def put(self, x, y, string, size, color, extra=""):
        """Text at a pixel position. textLength keeps the grid even if a viewer blocks the embedded font."""
        self.body.append(f'<text x="{x:g}" y="{y:g}" font-size="{size:g}" fill="{COLORS[color]}" '
                         f'textLength="{len(string) * size * .6:.4g}"{extra}>{escape(string, quote=False)}</text>')

    def during(self, start, end, period):
        """Attribute that shows an element only from start to end seconds of each period. At rest it is visible."""
        key = (round(start, 2), round(end, 2), period)
        if key not in self.timings:
            name = self.timings[key] = f"t{len(self.timings)}"
            at = lambda s: f"{s / period * 100:.4g}%"
            self.css.append(f"@keyframes {name}{{0%{{opacity:{int(start <= 0)}}}{at(start)}{{opacity:1}}{at(end)},100%{{opacity:0}}}}"
                            f".{name}{{animation:{name} {period}s step-end infinite}}")
        return f' class="{self.timings[key]}"'

    def render(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.width} {self.height}" role="img" xml:space="preserve">'
                f"<title>{escape(self.title)}</title><style>@font-face{{font-family:J;src:url(data:font/woff2;base64,{FONT})}}"
                f"text{{font-family:J,ui-monospace,Menlo,Consolas,monospace;white-space:pre}}{''.join(self.css)}"
                f"@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.moving{{display:none}}}}</style>"
                f'<rect width="{self.width}" height="{self.height}" rx="14" fill="{COLORS["ground"]}"/>{"".join(self.body)}</svg>\n')


class Card(Screen):
    """A 48 by 12 character window with its name set into the border."""
    SIZE, COLUMNS, ROWS = 25, 48, 12
    CELL, LINE = 15, 33

    def __init__(self, name, title):
        super().__init__(760, 424, title)
        rule = "─" * (self.COLUMNS - 5 - len(name))
        self.at(0, 0, "┌─", "deep")
        self.at(0, 3, name, "gold")
        self.at(0, 4 + len(name), rule + "┐", "deep")
        for row in range(1, self.ROWS - 1):
            self.at(row, 0, "│", "deep")
            self.at(row, self.COLUMNS - 1, "│", "deep")
        self.at(self.ROWS - 1, 0, "└" + "─" * (self.COLUMNS - 2) + "┘", "deep")

    def at(self, row, column, string, color, extra=""):
        self.put(20 + column * self.CELL, 39 + row * self.LINE, string, self.SIZE, color, extra)

    def walk(self, row, column, char, color, stops, period):
        """Move one character along a row. stops: (seconds, column offset); it jumps cell by cell."""
        name = f"w{len(self.css)}"
        frames = []
        for (start, a), (end, b) in zip(stops, stops[1:]):
            hops = max(1, abs(b - a))
            for hop in range(hops):
                offset = a + (hop if b > a else -hop if b < a else 0)
                frames.append((start + (end - start) * hop / hops, offset))
        frames.append(stops[-1])
        body = "".join(f"{s / period * 100:.4g}%{{transform:translateX({o * self.CELL}px)}}" for s, o in frames)
        self.css.append(f"@keyframes {name}{{{body}}}.{name}{{transform:translateX({stops[-1][1] * self.CELL}px);"
                        f"animation:{name} {period}s step-end infinite}}")
        return lambda extra="": self.at(row, column, char, color, f' class="{name}"{extra}')
