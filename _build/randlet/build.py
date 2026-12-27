#!/usr/bin/env python3
"""Builds Randlet's home page in every language: home.html filled with content/<language>.json.

    python3 _build/randlet/build.py

The pages it writes (randlet/index.html, randlet/zh/index.html, …) are published as they are; edit the
template or the copy here, not those pages. The privacy policy and the terms of use are not built:
their pages in randlet/privacy and randlet/terms-of-service*.html are edited directly, one per language.
"""
import json
import re
from html import escape
from pathlib import Path

# Set to True once Randlet is on the App Store: the pages then show the App Store badge, the Download
# button and Safari's app banner instead of "coming soon".
RELEASED = False
APP_STORE_ID = "6839460687"

HERE = Path(__file__).parent
SITE = HERE.parent.parent / "randlet"
URL = "https://app.sixiluo.com/randlet/"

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
    ("ru", "Русский", "ru", "russian"),
    ("ar", "العربية", "ar", "arabic"),
]
RIGHT_TO_LEFT = {"ar"}


def flatten(value, prefix=""):
    if isinstance(value, dict):
        items = value.items()
    elif isinstance(value, list):
        items = enumerate(value)
    else:
        return {prefix[:-1]: value}
    return {k: v for key, item in items for k, v in flatten(item, f"{prefix}{key}.").items()}


def link(language, root, indent):
    code, name, folder, _ = language
    href = root + (folder + "/" if folder else "")
    return f'{indent}<a href="{href}" data-lang="{folder or "en"}" hreflang="{code}" lang="{code}">{name}</a>\n'


def head(language):
    page = URL + (language[2] + "/" if language[2] else "")
    lines = [f'<meta name="apple-itunes-app" content="app-id={APP_STORE_ID}">'] if RELEASED else []
    lines.append(f'<link rel="canonical" href="{page}">')
    lines += [f'<link rel="alternate" hreflang="{code}" href="{URL}{folder + "/" if folder else ""}">'
              for code, _, folder, _ in LANGUAGES]
    lines.append(f'<link rel="alternate" hreflang="x-default" href="{URL}">')
    return "".join(f"    {line}\n" for line in lines)


REDIRECT = """    <script>
        // The first visit goes to the page in the browser's language, a later one to the language
        // picked from the menu.
        (function () {
            try {
                var folders = %s;
                var lang = ((navigator.languages && navigator.languages[0]) || navigator.language || "").toLowerCase();
                var folder = localStorage.getItem("randlet-lang");
                if (!folder && /^zh/.test(lang)) folder = /hant|-(tw|hk|mo)/.test(lang) ? "zh-hant" : "zh";
                if (!folder) folder = lang.split("-")[0].replace("pt", "pt-br");
                if (folders.indexOf(folder) >= 0) location.replace("./" + folder + "/" + location.hash);
            } catch (e) {}
        })();
    </script>
""" % json.dumps([folder for _, _, folder, _ in LANGUAGES if folder])


def build(language, template):
    code, name, folder, legal = language
    copy = flatten(json.loads((HERE / "content" / f"{code}.json").read_text("utf-8")))
    root = "../" if folder else "./"
    images = folder or "en"
    others = [other for other in LANGUAGES if other is not language]
    store = f"https://apps.apple.com/{'cn/' if code == 'zh-Hans' else ''}app/id{APP_STORE_ID}"
    badge = f"badge-{images}.svg" if (SITE / "images" / f"badge-{images}.svg").exists() else "badge-en.svg"
    soon, badge_alt, download = copy["getApp.soon"], copy["getApp.badge"], copy["getApp.download"]
    values = {
        **copy,
        "lang": code,
        "dir": ' dir="rtl"' if code in RIGHT_TO_LEFT else "",
        "url": URL + (folder + "/" if folder else ""),
        "root": root,
        "images": images,
        "legal": legal,
        "terms": "terms-of-service" + ("" if code == "en" else f"-{legal}"),
        "head": head(language),
        "redirect": "" if folder else REDIRECT,
        "languageMenu": (
            f'                <details class="languages">\n'
            f'                    <summary aria-label="{escape(copy["language"])}: {name}">{name}</summary>\n'
            f'                    <div>\n{"".join(link(other, root, " " * 24) for other in others)}'
            f'                    </div>\n'
            f'                </details>\n'),
        "languageLinks": (
            f'        <nav class="container language-links" aria-label="{escape(copy["language"])}">\n'
            f'{"".join(link(other, root, " " * 12) for other in others)}        </nav>\n'),
        "download": f'                <a class="get" href="{store}" target="_blank" rel="noopener">{download}</a>\n'
                    if RELEASED else "",
        "getApp": (f'                        <a class="badge" href="{store}" target="_blank" rel="noopener">'
                   f'<img src="{root}images/{badge}" alt="{escape(badge_alt)}" height="54"></a>\n')
                  if RELEASED else f'                        <p class="soon">{soon}</p>\n',
    }
    page = re.sub(r"\{\{(.*?)\}\}", lambda match: values[match[1]], template)
    # A heading's line-break hints do not belong in an attribute that repeats it.
    page = re.sub(r'="[^"<>]*<wbr>[^">]*(?:>[^">]*)*"', lambda match: match[0].replace("<wbr>", ""), page)
    path = SITE / folder / "index.html"
    path.parent.mkdir(exist_ok=True)
    path.write_text(page, "utf-8")
    print(path.relative_to(SITE.parent))


def main():
    template = (HERE / "home.html").read_text("utf-8")
    keys = set(flatten(json.loads((HERE / "content" / "en.json").read_text("utf-8"))))
    for language in LANGUAGES:
        copy = set(flatten(json.loads((HERE / "content" / f"{language[0]}.json").read_text("utf-8"))))
        assert copy == keys, (language[0], copy ^ keys)
        build(language, template)


if __name__ == "__main__":
    main()
