import streamlit.components.v1 as components
from pathlib import Path

component_folder = Path(__file__).parent / "tab_monitor_component"

tab_monitor = components.declare_component(
    "tab_monitor",
    path=str(component_folder)
)