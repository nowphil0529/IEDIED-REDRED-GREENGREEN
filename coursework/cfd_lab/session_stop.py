"""Close the running Fluent session (the GUI window closes too).

Usage: python session_stop.py [server_info_file]
"""
import os
import sys

from lab import SERVER_INFO, connect

info = sys.argv[1] if len(sys.argv) > 1 else SERVER_INFO
solver = connect(info, cleanup_on_exit=True)  # True is what makes exit() stop Fluent
solver.exit(wait=60)
if os.path.abspath(info) == SERVER_INFO and os.path.exists(info):
    os.remove(info)
print("Fluent session closed.")
