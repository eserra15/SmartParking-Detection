# -*- coding: utf-8 -*-
import sys
from pathlib import Path

# Añadir raíz del proyecto al path
ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT_DIR))

from orchestrator import run_sim

if __name__ == "__main__":
    SIM_DIR = Path(__file__).resolve().parent
    run_sim(str(SIM_DIR))


