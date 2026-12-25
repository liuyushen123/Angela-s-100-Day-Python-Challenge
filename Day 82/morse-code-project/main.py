from UI.TkinterManager import TkinterManager
from UI.MorseConverterUI import MorseConverterUI

if __name__ == "__main__":
    ui_manager = TkinterManager()

    app = MorseConverterUI(ui_manager)

    ui_manager.run()
