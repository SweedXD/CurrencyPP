import sys
from pathlib import Path

parent_folder_path = Path(__file__).resolve().parent
sys.path.insert(0, str(parent_folder_path))
sys.path.insert(0, str(parent_folder_path / 'lib'))
sys.path.insert(0, str(parent_folder_path / 'src'))

from currencypp import CurrencyPP

if __name__ == "__main__":
    plugin = CurrencyPP()
    plugin.run()
