import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.main_window import SysScopeApp


if __name__ == "__main__":
    app = SysScopeApp()
    app.run()
