# Defensive Intelligence

**By:** Luis Fernando Padrón

**Date:** 2026-12-15

## Objective and Purpose

Defensive Intelligence helps coaches and analysts at professional soccer clubs examine how a team defends as a unit. It uses SkillCorner Open Data exclusively, bringing player and ball positions, match events, phases of play, and available 3D body pose data together on a shared timeline.

Consider a switch of play. As the defending team shifts toward the ball, how far do the players spread out? How long does it take them to regain their earlier spacing? An analyst can replay the sequence, measure changes in team width and depth, and inspect individual movements at the same instant. The coaching staff can then judge whether the extra space reflects a planned adjustment or a gap worth addressing.

For a club, the business value lies in reducing duplicate preparation and making coaching discussions more specific. Analysts can reuse saved results across meetings, and coaches can turn a sequence into a training exercise with a clear objective, such as maintaining compactness during a switch of play. The application flags missing observations and leaves judgments about player intent and tactical success to the coaching staff.

## Architectural Overview

Defensive Intelligence runs locally as a Python application with a Streamlit interface. Its modules share the selected match, period, and time interval so staff can move from a team metric to the corresponding replay. The application stores match files, indexes, and results outside the project directory.

| Module | Role |
| --- | --- |
| Data Quality Inspector | Browses the match catalog and checks file integrity, tracking coverage, event timing, and body pose data quality. |
| Match Replay | Replays player and ball positions on a 2D field alongside match events. |
| Body Pose Explorer | Displays team movement, individual 3D skeletons, and motion sequences where pose data is available. |
| Tactical Episode Explorer | Lets analysts select a phase of play and include time before and after it for context. |
| Defensive Shape | Measures team width, depth, the area enclosed by the outermost players, and distances between teammates. |
| Defensive Breakdown | Flags sustained increases in selected spacing measures relative to a baseline for staff review. |
| Defensive Recovery | Tracks when each measure returns to its baseline range and how long it stays there. |
| Defensive Readiness | Describes observed posture, body orientation, and movement around a selected moment. |
| Defensive Episode Intelligence | Combines compatible results into a timeline, a recovery profile, and a player readiness matrix. |
| Tactical Workbench | Synchronizes tactical, orientation, regional pose, and individual player views on one clock. |

The **Scientific Evaluation** workspace is still in development. The repository includes a draft research protocol and tools to check it. The research hypotheses remain untested on match data.

## Prerequisites

| Component | Version or requirement | Installation |
| --- | --- | --- |
| Operating system | Windows, macOS, or Linux | Use the launcher for your platform. |
| Python | 3.12 or later | Include `venv` and either `pip` or `ensurepip`. |
| Launcher | `py` on Windows or Bash and `python3` on macOS or Linux | The startup script uses these tools to create the virtual environment. |
| Web browser | A current browser | Opens the local Streamlit interface. |
| Streamlit | `1.67.0` | Installed automatically from `requirements.txt` for the user interface. |
| pandas | `2.3.3` | Installed automatically for data processing. |
| Plotly | `6.9.0` | Installed automatically for interactive charts and field views. |
| Supporting Python packages | Versions pinned in `requirements.txt` | The startup script installs all applicable dependencies. |
| Git | Optional | Needed only if you clone the repository. You can also extract a ZIP archive. |

From the project directory, run `.\run.bat` in Windows PowerShell or `bash run.sh` on macOS or Linux. Open the local URL printed in the terminal, usually `http://localhost:8501`.

The initial package installation and catalog refresh require internet access. The default cache directory is `~/.cache/defensive-intelligence`. You can explore cached data offline and launch the application without downloading full tracking or body pose archives.
