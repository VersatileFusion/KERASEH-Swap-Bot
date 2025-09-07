#!/usr/bin/env python3
"""
Start KERASEH Swap Bot
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

from bot.main import main

if __name__ == "__main__":
    main()
