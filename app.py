from flask import Flask, render_template, request, make_response
import json
from pathlib import Path

app = Flask(__name__)

HISTORY_COOKIE = "color_history"
MAX_HISTORY = 12

COLOR_FILE = Path(__file__).resolve().parent / "css_color_names.txt"
COLOR_NAME_LIST = []
COLOR_NAME_SET = set()


def load_color_names():
    global COLOR_NAME_LIST, COLOR_NAME_SET
    if COLOR_FILE.exists():
        items = []
        for line in COLOR_FILE.read_text(encoding="utf-8").splitlines():
            value = line.strip()
            if not value:
                continue
            items.append(value.lower())
        COLOR_NAME_LIST = items
        COLOR_NAME_SET = set(items)


load_color_names()


def get_history():
    cookie = request.cookies.get(HISTORY_COOKIE)
    if not cookie:
        return []
    try:
        data = json.loads(cookie)
        if isinstance(data, list):
            return [str(x) for x in data]
    except Exception:
        pass
    return []


def save_history(response, history):
    response.set_cookie(HISTORY_COOKIE, json.dumps(history), max_age=30 * 24 * 60 * 60)
    return response


def normalize_color(value):
    return value.strip().lower()


def is_valid_color(value):
    return normalize_color(value) in COLOR_NAME_SET


@app.route("/", methods=["GET", "POST"])
def index():
    history = get_history()
    colors = None
    invalid_fields = []

    c1 = request.form.get("color1", "").strip() if request.method == "POST" else "red"
    c2 = request.form.get("color2", "").strip() if request.method == "POST" else "green"
    c3 = request.form.get("color3", "").strip() if request.method == "POST" else "blue"

    if request.method == "POST":
        if not c1:
            invalid_fields.append("color1")
        if not c2:
            invalid_fields.append("color2")
        if not c3:
            invalid_fields.append("color3")

        c1_norm = normalize_color(c1)
        c2_norm = normalize_color(c2)
        c3_norm = normalize_color(c3)

        if c1 and not is_valid_color(c1_norm):
            invalid_fields.append("color1")
        if c2 and not is_valid_color(c2_norm):
            invalid_fields.append("color2")
        if c3 and not is_valid_color(c3_norm):
            invalid_fields.append("color3")

        if not invalid_fields:
            colors = (c1_norm, c2_norm, c3_norm)
            item = "|".join(colors)
            if item in history:
                history.remove(item)
            history.insert(0, item)
            history = history[:MAX_HISTORY]

    response = make_response(render_template(
        "index.html",
        colors=colors,
        history=history,
        invalid_fields=invalid_fields,
        color1=c1,
        color2=c2,
        color3=c3,
        color_names=COLOR_NAME_LIST,
    ))

    if request.method == "POST" and not invalid_fields:
        save_history(response, history)

    return response


if __name__ == "__main__":
    app.run(debug=True)
