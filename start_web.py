#!/usr/bin/env python3
"""
Start KERASEH Swap Web App
"""

import subprocess
import sys
from pathlib import Path

project_root = Path(__file__).parent

if __name__ == "__main__":
    subprocess.run(["npm", "run", "dev"], cwd=project_root)
