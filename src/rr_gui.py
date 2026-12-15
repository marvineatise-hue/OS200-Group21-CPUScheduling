"""
Module 2 GUI: change the quantum / aging interval and watch the Gantt chart update.
Module owner: Hilary Gabriela Tagoe (225CS02000234)

Run from the project folder:  python src\rr_gui.py
"""

import glob
import os

from rr_priority import load_processes, round_robin, priority_aging, metrics

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
except ImportError:          # lets the helper functions be tested without a display
    tk = None

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
ALGOS = ["Round Robin", "Priority with aging"]


def compute(procs, algo, quantum, aging):
    """Run the chosen algorithm. Returns (title, gantt, metrics)."""
    if algo == ALGOS[0]:
        gantt, fin = round_robin(procs, quantum)
        title = f"Round Robin (quantum {quantum})"
    else:
        gantt, fin = priority_aging(procs, aging)
        title = f"Priority (aging every {aging})" if aging else "Priority (aging off)"
    return title, gantt, metrics(fin, gantt)


def draw(ax, title, gantt):
    """Draw one bar per time slice, one row per process."""
    ax.clear()
    pids = sorted({g[0] for g in gantt})
    for pid, s, e in gantt:
        idx = pids.index(pid)
        ax.broken_barh([(s, e - s)], (idx - 0.4, 0.8),
                       facecolors=f"C{idx % 10}", edgecolor="black")
    ax.set_yticks(range(len(pids)))
    ax.set_yticklabels(pids)
    ax.set_xlabel("Time")
    ax.set_title(title)
    ax.grid(axis="x", alpha=0.3)


class App:
    def __init__(self, root):
        self.root = root
        root.title("CPU Scheduling - Round Robin and Priority with aging")
        self.procs = []
        self.path = tk.StringVar()
        self.algo = tk.StringVar(value=ALGOS[0])
        self.quantum = tk.IntVar(value=2)
        self.aging = tk.IntVar(value=2)
        self.info = tk.StringVar()

        top = ttk.Frame(root, padding=8)
        top.pack(fill="x")
        top.columnconfigure(1, weight=1)

        ttk.Label(top, text="Input file").grid(row=0, column=0, sticky="w")
        files = sorted(glob.glob(os.path.join(DATA_DIR, "*.csv")))
        file_box = ttk.Combobox(top, textvariable=self.path, values=files)
        file_box.grid(row=0, column=1, sticky="ew", padx=6)
        file_box.bind("<<ComboboxSelected>>", lambda e: self.load())
        ttk.Button(top, text="Browse...", command=self.browse).grid(row=0, column=2)

        ttk.Label(top, text="Algorithm").grid(row=1, column=0, sticky="w")
        algo_box = ttk.Combobox(top, textvariable=self.algo, values=ALGOS, state="readonly")
        algo_box.grid(row=1, column=1, sticky="w", padx=6)
        algo_box.bind("<<ComboboxSelected>>", lambda e: self.on_algo())

        ttk.Label(top, text="Time quantum").grid(row=2, column=0, sticky="w")
        self.q_scale = tk.Scale(top, from_=1, to=10, orient="horizontal",
                                variable=self.quantum, command=lambda v: self.redraw())
        self.q_scale.grid(row=2, column=1, sticky="ew", padx=6)

        ttk.Label(top, text="Aging interval (0 = off)").grid(row=3, column=0, sticky="w")
        self.a_scale = tk.Scale(top, from_=0, to=10, orient="horizontal",
                                variable=self.aging, command=lambda v: self.redraw())
        self.a_scale.grid(row=3, column=1, sticky="ew", padx=6)

        self.fig = Figure(figsize=(9, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        ttk.Label(root, textvariable=self.info, padding=8).pack(fill="x")

        first = os.path.join(DATA_DIR, "basic.csv")
        if os.path.exists(first):
            self.path.set(first)
            self.load()
        self.on_algo()

    def browse(self):
        chosen = filedialog.askopenfilename(initialdir=DATA_DIR,
                                            filetypes=[("CSV files", "*.csv")])
        if chosen:
            self.path.set(chosen)
            self.load()

    def load(self):
        try:
            self.procs = load_processes(self.path.get())
        except (OSError, ValueError) as exc:
            messagebox.showerror("Cannot load file", str(exc))
            return
        self.redraw()

    def on_algo(self):
        rr = self.algo.get() == ALGOS[0]
        self.q_scale.config(state="normal" if rr else "disabled")
        self.a_scale.config(state="disabled" if rr else "normal")
        self.redraw()

    def redraw(self):
        if not self.procs:
            return
        title, gantt, m = compute(self.procs, self.algo.get(),
                                  self.quantum.get(), self.aging.get())
        draw(self.ax, title, gantt)
        self.fig.tight_layout()
        self.canvas.draw_idle()
        self.info.set(f"Avg waiting {m['avg_waiting']:.2f}    "
                      f"Avg turnaround {m['avg_turnaround']:.2f}    "
                      f"Avg response {m['avg_response']:.2f}    "
                      f"Context switches {m['context_switches']}")


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
