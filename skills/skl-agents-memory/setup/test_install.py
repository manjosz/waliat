#!/usr/bin/env python3
import sys
import os

os.chdir(r"e:\solo-park\third-party-lns\wali-lns\skills\skl-agents-memory\setup")

sys.argv = ['install_postgres.py', '--non-interactive', '--pgroot', 'C:\\Program Files\\PostgreSQL']

import scripts.install_postgres as ip
ip.main()
