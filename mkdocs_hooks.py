"""Publish lcp_pipeline/ (a ready-made static site) at the two lcp_pipeline.html addresses.

It lives outside docs/ because MkDocs would convert its Markdown pages, which the browser fetches.
"""
import shutil
from pathlib import Path

SOURCE = Path(__file__).parent / "lcp_pipeline"
TARGETS = {
    "40-tutoriais/lcp_pipeline": "pt-BR",
    "en/40-tutorials/lcp_pipeline": "en-US",
}


def on_post_build(config, **kwargs):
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
