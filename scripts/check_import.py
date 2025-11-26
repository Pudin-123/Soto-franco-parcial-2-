import importlib, traceback, sys
from pathlib import Path

# Asegurar que la raíz del proyecto está en sys.path
root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root))

try:
    m = importlib.import_module('alumnos.templatetags.alumnos_extras')
    print('Import ok', m)
except Exception:
    traceback.print_exc()
