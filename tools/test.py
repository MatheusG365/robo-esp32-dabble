"""Execute: python tools/test.py. Não exige bibliotecas Python de terceiros."""
import sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path[:0]=[str(root/'firmware'),str(root/'tests')]
from test_robot import run_all
run_all()
