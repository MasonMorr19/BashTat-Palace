"""BashTat on Streamlit: Bashkort Mind and Tatar Mind in one app.

    streamlit run streamlit_app.py

This file only starts app/app.py, the enhanced memory palace app. The laptop
and Streamlit Community Cloud run the very same file, so the two always match.
"""
import runpy
import sys
from pathlib import Path

APP = Path(__file__).resolve().parent / "app"
if str(APP) not in sys.path:
    sys.path.insert(0, str(APP))
runpy.run_path(str(APP / "app.py"), run_name="__main__")
