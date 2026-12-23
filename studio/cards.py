"""One ASCII window per project. Each acts out what the project does."""
import math
import random

from screen import Card


def reki():
    """Two runs on one time scale, a column per tick: 39 columns are 21.7 ms, 22 columns are 12.0 ms."""
    card, period, tick = Card("reki-megakernel", "Two runs on one time scale: 21.7 ms with gaps between steps, 12.0 ms packed together"), 8, .1

    def run(row, label, time, columns, char, color):
        card.at(row, 3, label, "mist")
        card.at(row, 3 + 39 - len(time), time, color, card.during(columns[-1] * tick + .3, period - .3, period))
        for line in (1, 2):
            card.at(row + line, 3, "".join("·" if c in columns else " " for c in range(columns[-1] + 1)), "deep")
        for c in columns:
            for line in (1, 2):
                card.at(row + line, 3 + c, char, color, card.during(.3 + c * tick, period - .3, period))

    run(2, "before", "21.7 ms", [c for c in range(39) if c % 4 != 3], "#", "slate")
    run(6, "after", "12.0 ms", list(range(22)), "#", "gold")
    card.at(9, 3, "one predict call on one H100", "slate")
    return card.render()


def ngrep():
    """The verse about the two ravens (Grimnismal 20, tr. Bellows 1923), searched for one of them."""
    card, period = Card("ngrep", "Searching four lines of the Edda for Munin finds two"), 8
    command = "ngrep Munin edda.txt"
    card.at(2, 3, "$", "gold")
    for i, char in enumerate(command):
        if char != " ":
            card.at(2, 5 + i, char, "mist", card.during(.3 + i * .06, period - .3, period))
    verse = ["O'er Mithgarth Hugin and Munin both", "Each day set forth to fly;",
             "For Hugin I fear lest he come not home,", "But for Munin my care is more."]
    for i, line in enumerate(verse):
        card.at(4 + i, 3, line, "slate")
        if "Munin" in line:
            here = line.index("Munin")
            found = card.during(1.8, period - .3, period)
            card.at(4 + i, 3, line[:here], "mist", found)
            card.at(4 + i, 3 + here, "Munin", "gold", found)
            card.at(4 + i, 8 + here, line[here + 5:], "mist", found)
    card.at(9, 3, "2 lines", "gold", card.during(2.1, period - .3, period))
    return card.render()


def nhttp3():
    """A fresh connection to its first byte: TCP, then TLS, then the request, against QUIC's single handshake."""
    card, period, leg, lane = Card("nhttp3", "First byte after three round trips over TCP and TLS, after two over QUIC"), 9, .7, 30

    def race(row, label, trips, color):
        card.at(row, 3, label, "mist")
        card.at(row + 1, 3, "you [", "mist")
        card.at(row + 1, 8, "·" * lane, "deep")
        card.at(row + 1, 8 + lane, "] app", "mist")
        legs = trips * 2 - 1
        ball = card.walk(row + 1, 8, "o", "gold", [(.3 + i * leg, (lane - 1) * (i % 2)) for i in range(legs + 1)], period)
        card.body.append(f"<g{card.during(.3, .3 + legs * leg, period)}><g class=\"moving\">")
        ball()
        card.body.append("</g></g>")
        for c in range(lane):
            card.at(row + 1, 7 + lane - c, "=", color, card.during(.3 + legs * leg + (c + 1) * leg / lane, period - .3, period))
        note = f"{trips} round trips"
        card.at(row, 43 - len(note), note, color, card.during(.3 + trips * 2 * leg, period - .3, period))

    race(2, "tcp + tls", 3, "slate")
    race(5, "quic", 2, "gold")
    card.at(9, 3, "until the first byte arrives", "slate")
    return card.render()


def tts():
    """Four voices get the same sentence. Dots are silence."""
    card, period, columns = Card("tts_bm", "Four voices start to speak after silences of different lengths"), 7, 32
    bars = "▁▂▃▄▅▆▇"
    for i, wait in enumerate((4, 11, 7, 16)):
        rng, row = random.Random(i + 5), 2 + i * 2
        card.at(row, 3, f"voice {'abcd'[i]}", "mist")
        for c in range(columns):
            shown = card.during(.3 + c * .09, period - .3, period)
            if c < wait:
                card.at(row, 12 + c, "·", "slate", shown)
            else:
                swell = abs(math.sin(c * .5 + i * 1.7)) * .75 + rng.random() * .25
                card.at(row, 12 + c, "▇" if c == wait else bars[min(6, int(swell * 7))], "gold" if c == wait else "slate", shown)
    return card.render()


def proof():
    """An agent has to show evidence before anyone agrees that the work is done."""
    card, period = Card("agent-proof-of-work", "An agent says done, is asked to prove it, and shows three pieces of evidence"), 9
    script = [(.3, 2, "agent", "done.", "slate"), (1.3, 3, "you", "prove it.", "mist"), (2.4, 5, "agent", "[ ] screenshot", "mist"),
              (2.4, 6, "", "[ ] test output", "mist"), (2.4, 7, "", "[ ] before and after", "mist"), (5.6, 9, "you", "done.", "gold")]
    for start, row, who, line, color in script:
        shown = card.during(start, period - .3, period)
        if who:
            card.at(row, 3, who, "slate", shown)
        card.at(row, 10, line, color, shown)
    for i in range(3):
        card.at(5 + i, 11, "x", "gold", card.during(3 + i * .7, period - .3, period))
    return card.render()


def taste():
    """The seven dimensions from the skill, searched and then settled."""
    card, period, lane, rng = Card("taste-create", "Seven sliders, from tone to image, wander and then settle"), 9, 26, random.Random(11)
    for i, (name, goal) in enumerate(zip(AXES, (6, 3, 21, 17, 9, 23, 13))):
        row = 2 + i
        card.at(row, 3, name, "mist")
        card.at(row, 16, "-" * lane, "deep")
        a, b = rng.randrange(lane), rng.randrange(lane)
        wait = i * .12
        stops = [(0, goal), (.6 + wait, goal), (1.6 + wait, a), (2 + wait, a), (3 + wait, b), (3.4 + wait, b), (4.6 + wait, goal), (period, goal)]
        card.walk(row, 16, "O", "gold", stops, period)()
    return card.render()


AXES = ("tone", "color", "typography", "space", "shape", "motion", "image")
CARDS = {"reki-megakernel": reki, "ngrep": ngrep, "nhttp3": nhttp3, "tts_bm": tts, "agent-proof-of-work": proof, "taste-create": taste}
