"""After the build: publish the LCP docs site and give the standalone tutorials the course theme.

lcp_pipeline/ lives outside docs/ because MkDocs would convert its Markdown pages, which the browser fetches.
"""
import os
import shutil
from pathlib import Path

SOURCE = Path(__file__).parent / "lcp_pipeline"
TARGETS = {
    "40-tutoriais/lcp_pipeline": "pt-BR",
    "en/40-tutorials/lcp_pipeline": "en-US",
}


FONTS = "https://fonts.googleapis.com/css2?family=Raleway:ital,wght@0,400..700;1,400..700&family=Russo+One&display=swap"


def on_post_build(config, **kwargs):
    styles = Path(config["site_dir"]) / "stylesheets"
    shutil.copy(SOURCE / "assets/palette.css", styles)
    publish_lcp_site(config)
    theme_tutorials(Path(config["site_dir"]), styles)


def theme_tutorials(site, styles):
    """Quarto renders each tutorial as one self-contained page, so it does not read the MkDocs styles."""
    for path in site.rglob("*.html"):
        page = path.read_text(encoding="utf-8")
        if 'name="generator" content="quarto' not in page[:2000]:
            continue
        base = os.path.relpath(styles, path.parent).replace(os.sep, "/")
        hrefs = (FONTS.replace("&", "&amp;"), f"{base}/palette.css", f"{base}/tutorial.css")
        links = "".join(f'<link rel="stylesheet" href="{href}">\n' for href in hrefs)
        path.write_text(page.replace("</head>", f"{links}</head>", 1), encoding="utf-8")


def publish_lcp_site(config):
    for folder, language in TARGETS.items():
        target = Path(config["site_dir"]) / folder
        # index.html in the target is the course page that links to the site.
        shutil.copytree(SOURCE, target, dirs_exist_ok=True, ignore=shutil.ignore_patterns("index.html"))
        page = (SOURCE / "index.html").read_text(encoding="utf-8")
        # Each course section opens in its own language; the PT / EN switch sets ?lang= and still works.
        script = (
            "<script>if (!new URLSearchParams(location.search).has('lang')) "
            f"history.replaceState(null, '', '?lang={language}' + location.hash)</script>"
        )
        if "</head>" not in page:
            raise ValueError("lcp_pipeline/index.html has no </head>: the page language cannot be set")
        (target / "lcp_pipeline.html").write_text(page.replace("</head>", f"  {script}\n</head>", 1), encoding="utf-8")
