"""Render aligned translations from UTF-8 JSON as an offline HTML reader."""
import argparse
import base64
from html import escape
import json
from pathlib import Path
import re
from string import Template

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "reader.html"
RTL_LANGS = set("ar arc ckb dv fa he iw khw ks nqo ps sd syr ug ur yi".split())
RTL_SCRIPTS = set("adlm arab hebr mand nkoo rohg samr syrc thaa".split())


def text(record, key):
    value = record.get(key) if isinstance(record, dict) else None
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Expected non-empty text for {key}.")
    return value


def language(record):
    tag = text(record, "lang")
    if not re.fullmatch(r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*", tag):
        raise ValueError("Use a language tag such as ja, zh-Hant or pt-BR.")
    parts = tag.lower().split("-")
    script = next((p for p in parts[1:] if len(p) == 4 and p.isalpha()), None)
    rtl = script in RTL_SCRIPTS if script else parts[0] in RTL_LANGS
    direction = record.get("dir", "rtl" if rtl else "ltr")
    if direction not in ("ltr", "rtl", "auto"):
        raise ValueError("dir must be ltr, rtl or auto.")
    return {"lang": tag, "dir": direction, "label": escape(text(record, "label"))}


def image_uri(root, name):
    path = (root / name).resolve()
    if root not in path.parents or Path(name).is_absolute() or not path.is_file():
        raise ValueError("Images must be files within the input directory.")
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        mime = "image/png"
    elif data.startswith(b"\xff\xd8\xff"):
        mime = "image/jpeg"
    elif data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        mime = "image/webp"
    else:
        raise ValueError("Use PNG, JPEG or WebP for figures.")
    return f"data:{mime};base64," + base64.b64encode(data).decode("ascii")


def render(data, root):
    values = {"title": escape(text(data, "title"))}
    languages = [language(data.get(side)) for side in ("source", "target")]
    for side, lang in zip(("source", "target"), languages):
        values.update({f"{side}_{key}": value for key, value in lang.items()})
    rows = data.get("rows")
    if not isinstance(rows, list) or not rows:
        raise ValueError("Provide a non-empty array of aligned rows.")
    html = []
    for number, row in enumerate(rows, start=1):
        if not isinstance(row, dict):
            raise ValueError(f"Expected a pair at row {number}.")
        kind = row.get("kind", "text")
        if kind not in ("text", "heading", "math", "figure"):
            raise ValueError(f"Unknown kind at row {number}.")
        html.append(f'<section class="pair {kind}">')
        for key, lang in zip(("left", "right"), languages):
            content = escape(text(row, key))
            direction = "ltr" if kind == "math" else lang["dir"]
            if kind == "figure":
                field = "right_image" if key == "right" and "right_image" in row else "image"
                uri = image_uri(root.resolve(), text(row, field))
                content = (f'<figure><img src="{uri}" alt="">'
                           f'<figcaption>{content}</figcaption></figure>')
            element = "h2" if kind == "heading" else "div"
            html.append(f'<{element} class="cell" lang="{lang["lang"]}" '
                        f'dir="{direction}">{content}</{element}>')
        html.append("</section>")
    values["rows"] = "\n".join(html)
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(values)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() not in (".html", ".htm"):
        parser.error("Choose an HTML output file.")
    if args.output.resolve() in {args.input.resolve(), TEMPLATE.resolve()}:
        parser.error("Keep the input and template intact.")
    try:
        data = json.loads(args.input.read_text(encoding="utf-8"))
        result = render(data, args.input.resolve().parent)
        args.output.write_text(result, encoding="utf-8")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
