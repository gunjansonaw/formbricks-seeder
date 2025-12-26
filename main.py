#!/usr/bin/env python3
"""
Formbricks Seeder CLI Application
Manages the lifecycle of a local Formbricks instance and seeds it with realistic data.
"""

import sys
import os
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from cli import main

if __name__ == "__main__":
    main()
