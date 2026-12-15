# OS200-Group21-CPUScheduling

A Python implementation and visualization suite for CPU scheduling algorithms—specifically Round Robin (RR) and Priority Scheduling—complete with Gantt chart generation, automated tests, and a graphical user interface (GUI).Table of ContentsProject StructurePrerequisitesEnvironment Setup (Windows / PowerShell)Modules & ScriptsRunning the ProjectRunning TestsTroubleshootingProject StructureOS200-Group21-CPUScheduling/
├── .venv/                  # Local Python virtual environment
├── src/
│   ├── rr_priority.py      # Core Round Robin & Priority scheduling logic and Gantt chart plotting
│   ├── rr_gui.py           # Graphical User Interface for interactive CPU scheduling
│   └── test_*.py           # Unit/pytest test suites for scheduling algorithms
├── scratch.py              # Quick execution script for generating Gantt chart images (e.g., gantt_rr.png)
├── gantt_rr.png            # Generated Gantt chart output image
└── README.md               # Project documentation
PrerequisitesPython 3.10+ (verified with Python 3.13 syntax error diagnostics)pip (Python package installer)Required Python Packages:matplotlib — Required by plot_gantt() in src/rr_priority.py for rendering and saving Gantt charts.pytest — Required for running the automated test suite in src/.tkinter — Standard library GUI toolkit (bundled with standard Windows Python installations) used by src/rr_gui.py.Environment Setup (Windows / PowerShell)Navigate to the project root:cd C:\Users\Gabriela\OS200-Group21-CPUScheduling
Create a virtual environment (if .venv does not exist yet):python -m venv .venv
Activate the virtual environment:
If PowerShell blocks script execution (PSSecurityException), allow scripts for the current terminal session first:Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
(Your prompt should now start with (.venv).)Alternative (without activating): You can invoke the virtual environment's Python executable directly:.\.venv\Scripts\python.exe -m pip install matplotlib pytest
Install dependencies:python -m pip install --upgrade pip
python -m pip install matplotlib pytest
If a requirements.txt file is present in the root directory, install all listed packages with:python -m pip install -r requirements.txt
Modules & Scriptssrc/rr_priority.pyImplements CPU scheduling logic for Round Robin (configurable time quantum) and Priority Scheduling.Calculates key scheduling metrics (waiting time, turnaround time, response time, and execution timeline).Provides plot_gantt(schedule, title) which builds a matplotlib.figure.Figure displaying process execution intervals over time.src/rr_gui.pyInteractive desktop GUI allowing users to configure processes (arrival time, burst time, priority), choose scheduling parameters (such as time quantum), run simulations, and view results.scratch.pyEntry-point script used to test scheduling runs and export Gantt chart visualizations directly to disk:plot_gantt(g, "Round Robin (quantum 2)").savefig("gantt_rr.png")
Running the ProjectGenerate a Gantt Chart via scratch.pypython .\scratch.py
This executes the configured Round Robin schedule (e.g., quantum = 2) and saves the resulting chart to gantt_rr.png in the project root.Launch the GUIpython .\src\rr_gui.py
Running TestsRun all tests inside src/ using pytest:python -m pytest src
Or using Python's built-in unittest runner:python -m unittest discover -s src
TroubleshootingError / IssueCauseFixModuleNotFoundError: No module named 'matplotlib'matplotlib is not installed in the active Python interpreter or .venv.Activate .venv and run python -m pip install matplotlib. Ensure your IDE interpreter is set to .venv\Scripts\python.exe.No module named pytestpytest is missing from .venv.Run python -m pip install pytest.Activate.ps1 cannot be loaded because running scripts is disabledWindows PowerShell Execution Policy blocks local scripts by default.Run Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass before .\.venv\Scripts\Activate.ps1, or run commands via .\.venv\Scripts\python.exe.SyntaxError: invalid syntax on """import glob in src\rr_gui.pyAn unclosed docstring/quote or stray """ appears before import glob (around line 6).Open src\rr_gui.py, remove or properly close the """ block above line 6 (or replace block comments with #), and save the file.AttributeError: 'NoneType' object has no attribute 'savefig'plot_gantt() in src/rr_priority.py does not return the matplotlib Figure object.Ensure plot_gantt() ends with return fig so .savefig("gantt_rr.png") can be chained onto it.