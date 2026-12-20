import sys
from ui import gui as ui_app

def main() -> int:
    return ui_app.SearchEngineApp(sys.argv, ui_app.__file__).run()

if __name__ == "__main__":
    sys.exit(main())