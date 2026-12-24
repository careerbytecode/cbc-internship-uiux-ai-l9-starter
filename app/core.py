"""The core of the contrast check: the WCAG contrast ratio of your Level 2 work (ux2_data.contrast) and your app's brand
colour, in plain Python. No web code here."""
import random
import re

import ux2_data as DD

from app.my_set import SET   # Day 1 writes app/my_set.py with your set number;      # your set number: the app
TITLE = "Contrast check"
FIELDS = {"text": {"type": "str", "max_len": 7}, "background": {"type": "str", "max_len": 7},
          "size": {"type": "choice", "choices": ["body", "big"]}}
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


def _shade(c, f):
    """The same colour f times darker (f < 1) or lighter (f > 1)."""
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    v = [max(0, min(255, int(x * f))) if f < 1 else max(0, min(255, int(x + (255 - x) * (f - 1)))) for x in v]
    return "#" + "".join(f"{x:02X}" for x in v)


def predict(x):
    """x = text, background and size. Returns label, score (ratio as percent of 7, max 100) and the why."""
    if not (HEX.match(x["text"]) and HEX.match(x["background"])):
        return {"label": "fail", "score": 0, "why": ["write colours as #RRGGBB, for example #1F2937"]}
    ratio = DD.contrast(x["text"], x["background"])
    aa, aaa = (4.5, 7.0) if x["size"] == "body" else (3.0, 4.5)
    label = "pass AAA" if ratio >= aaa else "pass AA" if ratio >= aa else "fail"
    why = [f"contrast {ratio}:1", f"{x['size']} text needs {aa}:1 for AA and {aaa}:1 for AAA"]
    if label == "fail":
        dark = DD.lum(x["background"]) > 0.4
        why.append(f"try {_shade(x['text'], 0.5) if dark else _shade(x['text'], 1.6)} for the text")
    return {"label": label, "score": int(min(100, 100 * ratio / 7)), "why": why}


def sample(s, k):
    """A real-looking pair for set s: the brand colour, greys and white, as designers try them."""
    r = random.Random(5600 + 31 * s + k); brand = DD.shop(s)["brand"]
    pal = [brand, "#FFFFFF", "#111827", "#6B7280", "#9CA3AF", "#F3F4F6", "#1F2937"]
    a, b = r.sample(pal, 2)
    return {"text": a, "background": b, "size": r.choice(["body", "big"])}


CASES = [   # 8 cases the design lead checked
    ({"text": "#000000", "background": "#FFFFFF", "size": "body"}, "pass AAA"),
    ({"text": "#111827", "background": "#FFFFFF", "size": "body"}, "pass AAA"),
    ({"text": "#FFFFFF", "background": "#000000", "size": "big"}, "pass AAA"),
    ({"text": "#767676", "background": "#FFFFFF", "size": "body"}, "pass AA"),
    ({"text": "#FFFFFF", "background": "#FFFFFF", "size": "body"}, "fail"),
    ({"text": "#CCCCCC", "background": "#FFFFFF", "size": "body"}, "fail"),
    ({"text": "#FFFF00", "background": "#FFFFFF", "size": "big"}, "fail"),
    ({"text": "red", "background": "#FFFFFF", "size": "body"}, "fail"),
]
