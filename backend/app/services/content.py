import markdown_it
from mdit_py_plugins.front_matter import front_matter_plugin
from mdit_py_plugins.footnote import footnote_plugin


def md_to_html(md_text: str) -> str:
    md = markdown_it.MarkdownIt("default", {"typographer": True, "html": True})
    front_matter_plugin(md)
    footnote_plugin(md)
    md.enable("table")
    return md.render(md_text)
