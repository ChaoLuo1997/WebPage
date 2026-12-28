#!/usr/bin/env python3
"""Builds Noteday's home page in every language: home.html filled with content/<language>.json.

    python3 _build/noteday/build.py

The pages it writes (noteday/index.html, noteday/zh/index.html, …) are published as they are; edit the
template or the copy here, not those pages. The privacy policy and the terms of use are not built: their
pages in noteday/privacy and noteday/terms-of-service*.html are edited directly, one per language.

Screenshots are in noteday/images/<folder of the page>. A language shows the English ones until its folder
has every file images/en has, and the English App Store badge until there is a badge-<folder>.svg.
"""
import json
import re
from html import escape
from pathlib import Path

APP_STORE_ID = "1545736323"

HERE = Path(__file__).parent
SITE = HERE.parent.parent / "noteday"
URL = "https://app.sixiluo.com/noteday/"

# language, its own name, folder of its page and its screenshots, name of its legal pages
LANGUAGES = [
    ("en", "English", "", "english"),
    ("zh-Hans", "简体中文", "zh", "simplifiedchinese"),
    ("zh-Hant", "繁體中文", "zh-hant", "traditionalchinese"),
    ("ja", "日本語", "ja", "japanese"),
    ("ko", "한국어", "ko", "korean"),
    ("de", "Deutsch", "de", "german"),
    ("fr", "Français", "fr", "french"),
    ("es", "Español", "es", "spanish"),
    ("it", "Italiano", "it", "italian"),
    ("pt-BR", "Português (Brasil)", "pt-br", "portuguese"),
    ("id", "Bahasa Indonesia", "id", "indonesian"),
    ("vi", "Tiếng Việt", "vi", "vietnamese"),
    ("th", "ไทย", "th", "thai"),
]


def flatten(value, prefix=""):
    if isinstance(value, dict):
        items = value.items()
    elif isinstance(value, list):
        items = enumerate(value)
    else:
        return {prefix[:-1]: value}
    return {k: v for key, item in items for k, v in flatten(item, f"{prefix}{key}.").items()}


def read_copy(code):
    return flatten(json.loads((HERE / "content" / f"{code}.json").read_text("utf-8")))


def link(language, root):
    code, name, folder, _ = language
    href = root + (folder + "/" if folder else "")
    return f'{" " * 24}<a href="{href}" data-lang="{folder or "en"}" hreflang="{code}" lang="{code}">{name}</a>\n'


def head(language):
    page = URL + (language[2] + "/" if language[2] else "")
    lines = [f'<link rel="canonical" href="{page}">']
    lines += [f'<link rel="alternate" hreflang="{code}" href="{URL}{folder + "/" if folder else ""}">'
              for code, _, folder, _ in LANGUAGES]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{URL}">')
    return "".join(f"    {line}\n" for line in lines)


GLOBE = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">'
         '<circle cx="12" cy="12" r="9"/><ellipse cx="12" cy="12" rx="4" ry="9"/><path d="M3.5 9h17M3.5 15h17"/></svg>')

REDIRECT = """    <script>
        // The first visit goes to the page in the browser's language, a later one to the language
        // picked from the menu.
        (function () {
            try {
                var folders = %s;
                var lang = ((navigator.languages && navigator.languages[0]) || navigator.language || "").toLowerCase();
                var folder = localStorage.getItem("noteday-lang");
                if (!folder && /^zh/.test(lang)) folder = /hant|-(tw|hk|mo)/.test(lang) ? "zh-hant" : "zh";
                if (!folder) folder = lang.split("-")[0].replace("pt", "pt-br");
                if (folders.indexOf(folder) >= 0) location.replace("./" + folder + "/" + location.hash);
            } catch (e) {}
        })();
    </script>
""" % json.dumps([folder for _, _, folder, _ in LANGUAGES if folder])


def screenshots(folder):
    files = {path.name for path in (SITE / "images" / "en").iterdir() if not path.name.startswith(".")}
    own = SITE / "images" / folder
    return folder if folder and all((own / name).exists() for name in files) else "en"


def build(language, template):
    code, name, folder, legal = language
    copy = read_copy(code)
    root = "../" if folder else "./"
    badge = f"badge-{folder}.svg" if folder and (SITE / "images" / f"badge-{folder}.svg").exists() else "badge-en.svg"
    values = {
        **copy,
        "lang": code,
        "root": root,
        "images": screenshots(folder),
        "badge": badge,
        "store": f"https://apps.apple.com/{'cn/' if code == 'zh-Hans' else ''}app/id{APP_STORE_ID}",
        "legal": legal,
        "terms": "terms-of-service" + ("" if legal == "english" else f"-{legal}"),
        "head": head(language),
        "redirect": "" if folder else REDIRECT,
        "languageMenu": (
            f'                <details class="languages">\n'
            f'                    <summary aria-label="{escape(copy["language"])}: {name}">{GLOBE}<span>{name}</span></summary>\n'
            f'                    <div>\n{"".join(link(other, root) for other in LANGUAGES if other is not language)}'
            f'                    </div>\n'
            f'                </details>\n'),
    }
    page = re.sub(r"\{\{(.*?)\}\}", lambda match: values[match[1]], template)
    path = SITE / folder / "index.html"
    path.parent.mkdir(exist_ok=True)
    path.write_text(page, "utf-8")
    print(path.relative_to(SITE.parent))


def main():
    template = (HERE / "home.html").read_text("utf-8")
    keys = set(read_copy("en"))
    for language in LANGUAGES:
        copy = set(read_copy(language[0]))
        assert copy == keys, (language[0], copy ^ keys)
    for language in LANGUAGES:
        build(language, template)


if __name__ == "__main__":
    main()
