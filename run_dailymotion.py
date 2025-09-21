#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys

# Add utils directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'utils'))

from utils.run_dailymotion import main

if __name__ == "__main__":
    main()
