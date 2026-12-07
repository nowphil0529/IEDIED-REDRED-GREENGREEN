# cfd_lab: interactive Fluent GUI session driven from Claude

One Fluent GUI window stays open; every command below is a short Python process that
attaches to it via `session/server_info.txt`, does one thing, and detaches.
Run from this folder with `..\.venv\Scripts\python.exe <script>`.

| Script | What it does |
|---|---|
| `session_start.py [procs]` | Start Fluent GUI (reuses a live session) |
| `session_status.py` | Print models, BCs, graphics objects (read-only) |
| `load_case.py cases/<name>/case.json` | Build mesh from case.json, read it, apply setup, show mesh |
| `solve.py [iters] [--continue]` | Hybrid init (unless --continue) + iterate; residuals plot live |
| `show.py mesh / residuals / <field>...` | Display in GUI, e.g. `velocity-magnitude`, `pressure`, `axial-velocity` |
| `fl_cmd.py "<code>"` | One ad-hoc PyFluent statement (`s` = solver.settings) |
| `pipe_profile.py <case.json> <x_mm>...` | Export profiles, compare with laminar theory |
| `lecture06_post.py <case.json>` | Turbulent pipe: profiles at 5/10/20/50/300 mm, Darcy f from Cf and dp/dx |
| `couette_post.py <case.json> <x_mm>...` | Couette: Fluent XY plot u(y), contour, wall forces (depth = b), compare with u = Uy/a, F = (mu U/a) L b |
| `dismiss_dialog.ps1` | Press OK on a Fluent "Error" dialog (run with `powershell -ExecutionPolicy Bypass -File`) |
| `session_stop.py` | Close Fluent |

Every display also saves `snapshots/<name>.png` so Claude can check what the window shows.

## Notes
- Student license: only ONE Fluent process at a time. A second launch fails with
  "Unexpected license problem". Always check for a running session first.
- `connect()` uses `cleanup_on_exit=False`; only `session_stop.py` uses True, which is what
  lets `exit()` actually close Fluent.
- `SERVER_INFO_DIR` must be set before importing PyFluent (done in `lab.py`).
- Self-made meshes have no cell-zone surface; `load_case.py` creates `fluid-surface` so
  contours fill the area instead of colouring only lines.
- Any failed command can open a modal "Error" dialog in the GUI; until it is closed every later
  command hangs. Run `dismiss_dialog.ps1` when a script stalls.
- case.json options: `geometry.edges` renames/retypes the rectangle edges, `mesh.periodic` makes a
  translational periodic pair (via TUI), `bc.moving_wall` sets a translational wall speed in +x,
  `bc.inlet_turbulence` sets intensity + hydraulic diameter, `physics.k_epsilon_model`/`wall_treatment`.
- Periodic pressure gradient is set via `s.setup.boundary_conditions.settings.periodic_conditions`
  (`mesh.periodic_pressure_gradient`, default 0); the TUI pressure-gradient-specification command errors.
- File paths passed to Fluent (write_case_data, export) must be absolute: Fluent's working directory
  is not cfd_lab.
- Line surfaces need 3-component points ([x, y, 0]) even in 2D.
- XY plot with position on the y axis: set position_on_x_axis = False, then position_on_y_axis = True,
  then x_axis_function (other orders are rejected or plot the wrong field).
- In axisymmetric runs the axial velocity is `axial-velocity` (not `x-velocity`).
- `session/server_info.txt` holds the session password: do not print or share it.

## New assignment
Results live per week outside this folder: `../week05/`, `../week06/` (case.json + work/ + plots).

1. Read the problem, write `../weekNN/case.json` (geometry, mesh, physics, bc, solver,
   hand_calc), confirm the values with the user.
2. `load_case.py` -> `solve.py` -> `show.py ...` -> a postprocess script comparing with theory.
3. Geometries other than `geometry/rect_axisym.py` need a new generator in `geometry/`
   (or Fluent Meshing for complex shapes - not yet tested on the student license).
