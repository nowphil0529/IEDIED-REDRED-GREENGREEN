"""Shared helpers for the interactive Fluent lab: one GUI session, many short commands.

Units: SI (m, kg, s, Pa).
Every command script connects to the running Fluent GUI through session/server_info.txt,
does its job, and returns without closing Fluent (cleanup_on_exit=False).
"""
import glob
import os
import shutil

LAB = os.path.dirname(os.path.abspath(__file__))
SESSION_DIR = os.path.join(LAB, "session")
SERVER_INFO = os.path.join(SESSION_DIR, "server_info.txt")  # contains a password: never print it
SNAP_DIR = os.path.join(LAB, "snapshots")
os.environ.setdefault("AWP_ROOT261", r"C:\Program Files\ANSYS Inc\ANSYS Student\v261")
# PyFluent reads this at import time; Fluent writes the server-info file relative to its cwd,
# so launch_gui() also starts Fluent in SESSION_DIR.
os.environ["SERVER_INFO_DIR"] = SESSION_DIR

import ansys.fluent.core as pyfluent  # noqa: E402


def connect(server_info=SERVER_INFO, cleanup_on_exit=False):
    """Attach to the running Fluent session; raises if none is running.

    Keep cleanup_on_exit=False for normal commands: with True, exit() also shuts Fluent down.
    """
    if not os.path.exists(server_info):
        raise SystemExit("No Fluent session. Start one with: python session_start.py")
    return pyfluent.connect_to_fluent(server_info_file_name=server_info, cleanup_on_exit=cleanup_on_exit)


def is_alive(server_info=SERVER_INFO):
    try:
        solver = connect(server_info)
        return solver.is_active()
    except (Exception, SystemExit):
        return False


def launch_gui(dimension=2, processors=1):
    """Start Fluent with its GUI and keep the connection file at session/server_info.txt."""
    os.makedirs(SESSION_DIR, exist_ok=True)
    before = set(glob.glob(os.path.join(SESSION_DIR, "serverinfo-*.txt")))
    solver = pyfluent.launch_fluent(
        product_version="26.1.0",
        dimension=dimension,
        precision="double",
        processor_count=processors,
        mode="solver",
        ui_mode="gui",
        cwd=SESSION_DIR,
        cleanup_on_exit=False,
        start_watchdog=False,
    )
    new = set(glob.glob(os.path.join(SESSION_DIR, "serverinfo-*.txt"))) - before
    if len(new) != 1:
        print("WARNING: server-info file not found in session/; Fluent is running but "
              "later commands cannot attach. Close Fluent and report this.")
        return solver
    shutil.copyfile(new.pop(), SERVER_INFO)
    return solver


def snapshot(solver, name, folder=SNAP_DIR):
    """Save the active Fluent graphics window as PNG so Claude can look at it."""
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, f"{name}.png")
    if os.path.exists(path):
        os.remove(path)  # Fluent would otherwise ask before overwriting
    pic = solver.settings.results.graphics.picture
    pic.driver_options.hardcopy_format = "png"
    pic.use_window_resolution = False
    pic.x_resolution, pic.y_resolution = 1600, 700
    pic.save_picture(file_name=path)
    return path
