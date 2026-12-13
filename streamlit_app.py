"""BashTat Explorer on Streamlit: shows the very same page as explorer/index.html.

    streamlit run streamlit_app.py

Nothing here re-implements the app. It reads explorer/index.html, puts style.css,
data.js and app.js inside it, and hands the page to Streamlit. Change the page,
and both versions change together. Clips play from the public GitHub repo.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent / "explorer"


def page_html() -> str:
    """explorer/index.html with its three files inlined (also used by the parity test)."""
    html = (HERE / "index.html").read_text(encoding="utf-8")
    parts = {
        '<link rel="stylesheet" href="style.css">': "<style>\n" + (HERE / "style.css").read_text(encoding="utf-8") + "\n</style>",
        '<script src="data.js"></script>': "<script>\nwindow.BASHTAT_HOSTED = true;\n"
                                           + (HERE / "data.js").read_text(encoding="utf-8") + "\n</script>",
        '<script src="app.js"></script>': "<script>\n" + (HERE / "app.js").read_text(encoding="utf-8") + "\n</script>",
    }
    for tag, inline in parts.items():
        if tag not in html:
            raise RuntimeError(f"explorer/index.html no longer has {tag!r}; update streamlit_app.py")
        html = html.replace(tag, inline)
    return html


def main():
    import streamlit as st
    import streamlit.components.v1 as components

    st.set_page_config(page_title="BashTat Explorer · БашТат", page_icon="🏮", layout="wide")
    st.markdown("<style>.block-container{padding-top:3rem;padding-bottom:0}</style>", unsafe_allow_html=True)
    components.html(page_html(), height=1400, scrolling=True)


if __name__ == "__main__":
    main()
