"""Start one Fluent GUI session that later commands attach to.

Usage: python session_start.py [processors]
Does nothing if a session from session/server_info.txt is still alive.
"""
import sys

from lab import is_alive, launch_gui

if is_alive():
    print("Fluent session already running; reusing it.")
else:
    launch_gui(dimension=2, processors=int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    print("Fluent GUI started. Connection file: session/server_info.txt")
