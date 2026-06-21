"""
====================================================================
 SMART TASK MANAGER
====================================================================
A modern, minimal To-Do List desktop application built with
Python's built-in Tkinter library.

DESIGN NOTE - Limited Color Palette:
    This app intentionally uses only 4 colors (in light & dark
    variants):
        White       -> backgrounds / text on dark surfaces
        Black       -> primary text / strong emphasis
        Grey        -> secondary text, borders, surfaces
        Light Blue  -> accent color (buttons, highlights, tags)

HOW TO RUN:
    python main.py
    (Tkinter ships with standard Python, so no extra installs
    are needed.)

FILE STRUCTURE:
    task_manager/
        main.py        <- this file
        tasks.json     <- where all tasks are saved automatically
        assets/        <- reserved for future icons/images
====================================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
import json
import os
from datetime import datetime, date


# ====================================================================
# 1. CONSTANTS & CONFIGURATION
# ====================================================================

# tasks.json always lives next to this script, no matter where the
# app is launched from.
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks.json")

CATEGORIES = ["Work", "Personal", "Study", "Important"]
PRIORITIES = ["High", "Medium", "Low"]
PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}  # used for sorting

FONT_FAMILY = "Segoe UI"  # Tk silently substitutes a default font if missing

# Two themes built from ONLY White / Black / Grey / Light Blue.
LIGHT_THEME = {
    "bg_app": "#FFFFFF",
    "bg_sidebar": "#F4F5F7",
    "bg_card": "#FFFFFF",
    "bg_card_done": "#F7F7F7",
    "bg_input": "#FFFFFF",
    "border": "#E0E0E0",
    "text_primary": "#1A1A1A",
    "text_secondary": "#757575",
    "text_muted": "#9E9E9E",
    "accent": "#4FA3D1",          # light blue
    "accent_soft": "#DCEEF7",     # pale light blue (badges)
    "accent_text": "#FFFFFF",
    "danger_bg": "#1A1A1A",       # overdue badge (black/white only)
    "danger_text": "#FFFFFF",
}

DARK_THEME = {
    "bg_app": "#1A1A1A",
    "bg_sidebar": "#121212",
    "bg_card": "#262626",
    "bg_card_done": "#202020",
    "bg_input": "#2E2E2E",
    "border": "#3A3A3A",
    "text_primary": "#FFFFFF",
    "text_secondary": "#B5B5B5",
    "text_muted": "#7E7E7E",
    "accent": "#5DADE2",
    "accent_soft": "#274352",
    "accent_text": "#1A1A1A",
    "danger_bg": "#FFFFFF",
    "danger_text": "#1A1A1A",
}


# ====================================================================
# 2. DATA LAYER  (load / save tasks.json)
# ====================================================================

def load_tasks():
    """Load the task list from tasks.json. Returns [] if missing/corrupt."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []


def save_tasks(tasks):
    """Save the given list of task dictionaries to tasks.json."""
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(tasks, f, indent=4)
    except OSError as e:
        messagebox.showerror("Save Error", f"Could not save tasks:\n{e}")


def generate_task_id(tasks):
    """Generate a new unique integer ID for a task."""
    if not tasks:
        return 1
    return max(t["id"] for t in tasks) + 1


def is_valid_date(date_text):
    """Check whether date_text follows the YYYY-MM-DD format."""
    try:
        datetime.strptime(date_text, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def is_overdue(task):
    """True if a task's due date has passed and it is not completed yet."""
    if task["completed"] or not task.get("due_date"):
        return False
    try:
        due = datetime.strptime(task["due_date"], "%Y-%m-%d").date()
        return due < date.today()
    except ValueError:
        return False


# ====================================================================
# 3. MAIN APPLICATION CLASS
# ====================================================================

class SmartTaskManager(tk.Tk):
    """The main application window for Smart Task Manager."""

    def __init__(self):
        super().__init__()

        # ---- window setup ----
        self.title("Smart Task Manager")
        self.geometry("1100x700")
        self.minsize(860, 560)

        # ---- application state ----
        self.tasks = load_tasks()
        self.dark_mode = False
        self.theme = LIGHT_THEME
        self.current_filter = "all"        # all | pending | completed
        self.current_category = "All"      # All | Work | Personal | Study | Important
        self.sort_mode = "Due Date"         # Due Date | Priority | Newest
        self.search_query = ""

        self.configure(bg=self.theme["bg_app"])
        self._configure_ttk_styles()
        self._build_layout()
        self.refresh_task_list()

    # ------------------------------------------------------------------
    # TTK STYLE CONFIGURATION (comboboxes, scrollbar, progress bar)
    # ------------------------------------------------------------------
    def _configure_ttk_styles(self):
        theme = self.theme
        style = ttk.Style()
        style.theme_use("clam")

        style.configure("TCombobox",
                         fieldbackground=theme["bg_input"],
                         background=theme["bg_input"],
                         foreground=theme["text_primary"],
                         arrowcolor=theme["text_secondary"],
                         bordercolor=theme["border"])
        style.map("TCombobox", fieldbackground=[("readonly", theme["bg_input"])])

        self.option_add("*TCombobox*Listbox.background", theme["bg_input"])
        self.option_add("*TCombobox*Listbox.foreground", theme["text_primary"])
        self.option_add("*TCombobox*Listbox.selectBackground", theme["accent"])
        self.option_add("*TCombobox*Listbox.selectForeground", theme["accent_text"])

        style.configure("Vertical.TScrollbar",
                         background=theme["border"], troughcolor=theme["bg_app"],
                         bordercolor=theme["bg_app"], arrowcolor=theme["text_secondary"])

        style.configure("Custom.Horizontal.TProgressbar",
                         troughcolor=theme["border"], background=theme["accent"],
                         bordercolor=theme["border"], lightcolor=theme["accent"],
                         darkcolor=theme["accent"])

    # ------------------------------------------------------------------
    # LAYOUT BUILDERS
    # ------------------------------------------------------------------
    def _build_layout(self):
        """Build the overall layout: sidebar | (topbar + stats + tasks)."""
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self._build_sidebar()

        self.main_container = tk.Frame(self, bg=self.theme["bg_app"])
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.grid_rowconfigure(2, weight=1)
        self.main_container.grid_columnconfigure(0, weight=1)

        self._build_topbar(self.main_container)
        self._build_stats_bar(self.main_container)
        self._build_task_area(self.main_container)

    def _build_sidebar(self):
        theme = self.theme
        self.sidebar = tk.Frame(self, bg=theme["bg_sidebar"], width=240)
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self.sidebar.grid_propagate(False)

        pad = {"padx": 18}

        # ---- app title ----
        tk.Label(self.sidebar, text="\U0001F5C2  Smart Task", font=(FONT_FAMILY, 16, "bold"),
                 bg=theme["bg_sidebar"], fg=theme["text_primary"]
                 ).pack(anchor="w", pady=(22, 0), **pad)
        tk.Label(self.sidebar, text="Manager", font=(FONT_FAMILY, 16, "bold"),
                 bg=theme["bg_sidebar"], fg=theme["accent"]
                 ).pack(anchor="w", pady=(0, 20), **pad)

        # ---- add task button ----
        add_btn = tk.Button(self.sidebar, text="+  Add New Task", command=self.open_add_dialog,
                             bg=theme["accent"], fg=theme["accent_text"],
                             font=(FONT_FAMILY, 10, "bold"), relief="flat", cursor="hand2",
                             activebackground=theme["accent"], activeforeground=theme["accent_text"],
                             bd=0, pady=10)
        add_btn.pack(fill="x", padx=18, pady=(0, 18))

        # ---- view filters ----
        tk.Label(self.sidebar, text="VIEW", font=(FONT_FAMILY, 9, "bold"),
                 bg=theme["bg_sidebar"], fg=theme["text_muted"]
                 ).pack(anchor="w", pady=(0, 6), **pad)

        self.nav_buttons = {}
        for key, label in [("all", "All Tasks"), ("pending", "Pending"), ("completed", "Completed")]:
            btn = self._make_nav_button(self.sidebar, label, lambda k=key: self.set_filter(k))
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = btn

        # ---- categories ----
        tk.Label(self.sidebar, text="CATEGORIES", font=(FONT_FAMILY, 9, "bold"),
                 bg=theme["bg_sidebar"], fg=theme["text_muted"]
                 ).pack(anchor="w", pady=(16, 6), **pad)

        self.category_buttons = {}
        all_cat_btn = self._make_nav_button(self.sidebar, "All Categories", lambda: self.set_category("All"))
        all_cat_btn.pack(fill="x", padx=10, pady=2)
        self.category_buttons["All"] = all_cat_btn
        for cat in CATEGORIES:
            btn = self._make_nav_button(self.sidebar, cat, lambda c=cat: self.set_category(c))
            btn.pack(fill="x", padx=10, pady=2)
            self.category_buttons[cat] = btn

        # ---- spacer pushes progress + theme toggle to the bottom ----
        tk.Frame(self.sidebar, bg=theme["bg_sidebar"]).pack(fill="both", expand=True)

        self._build_progress(self.sidebar)

        self.theme_btn = tk.Button(
            self.sidebar, text=("\u2600  Light Mode" if self.dark_mode else "\U0001F319  Dark Mode"),
            command=self.toggle_theme, bg=theme["bg_sidebar"], fg=theme["text_primary"],
            font=(FONT_FAMILY, 10), relief="flat", cursor="hand2",
            activebackground=theme["border"], bd=0, anchor="w", padx=18, pady=10)
        self.theme_btn.pack(fill="x", pady=(10, 18))

    def _make_nav_button(self, parent, text, command):
        """Create a flat, full-width sidebar navigation button."""
        return tk.Button(parent, text=text, command=command, anchor="w",
                          bg=parent["bg"], fg=self.theme["text_secondary"],
                          font=(FONT_FAMILY, 10), relief="flat", cursor="hand2",
                          activebackground=self.theme["border"], bd=0, padx=8, pady=8)

    def _build_progress(self, parent):
        theme = self.theme
        frame = tk.Frame(parent, bg=parent["bg"])
        frame.pack(fill="x", padx=18, pady=(0, 6))

        tk.Label(frame, text="PROGRESS", font=(FONT_FAMILY, 9, "bold"),
                 bg=parent["bg"], fg=theme["text_muted"]).pack(anchor="w")

        self.progress_label = tk.Label(frame, text="0% complete", font=(FONT_FAMILY, 9),
                                        bg=parent["bg"], fg=theme["text_secondary"])
        self.progress_label.pack(anchor="w", pady=(2, 4))

        self.progress_bar = ttk.Progressbar(frame, style="Custom.Horizontal.TProgressbar",
                                             orient="horizontal", mode="determinate", length=100)
        self.progress_bar.pack(fill="x")

    def _build_topbar(self, parent):
        theme = self.theme
        topbar = tk.Frame(parent, bg=theme["bg_app"], height=78)
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.grid_propagate(False)
        topbar.grid_columnconfigure(0, weight=1)

        # ---- search box ----
        search_frame = tk.Frame(topbar, bg=theme["bg_input"], highlightthickness=1,
                                 highlightbackground=theme["border"])
        search_frame.grid(row=0, column=0, sticky="w", padx=24, pady=20)
        tk.Label(search_frame, text="\U0001F50D", bg=theme["bg_input"], fg=theme["text_muted"]
                 ).pack(side="left", padx=(10, 4))

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self._on_search_change)
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, font=(FONT_FAMILY, 10),
                                 bg=theme["bg_input"], fg=theme["text_primary"], relief="flat",
                                 width=28, bd=6, insertbackground=theme["text_primary"])
        search_entry.pack(side="left", padx=(0, 8), pady=6)

        # ---- sort dropdown ----
        sort_frame = tk.Frame(topbar, bg=theme["bg_app"])
        sort_frame.grid(row=0, column=1, sticky="e", padx=24)
        tk.Label(sort_frame, text="Sort by:", font=(FONT_FAMILY, 10),
                 bg=theme["bg_app"], fg=theme["text_secondary"]).pack(side="left", padx=(0, 6))

        self.sort_var = tk.StringVar(value=self.sort_mode)
        sort_combo = ttk.Combobox(sort_frame, textvariable=self.sort_var, state="readonly",
                                   values=["Due Date", "Priority", "Newest"], width=12,
                                   font=(FONT_FAMILY, 9))
        sort_combo.pack(side="left")
        sort_combo.bind("<<ComboboxSelected>>", self._on_sort_change)

    def _build_stats_bar(self, parent):
        theme = self.theme
        bar = tk.Frame(parent, bg=theme["bg_app"])
        bar.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))

        self.stat_cards = {}
        items = [("total", "Total Tasks"), ("completed", "Completed"), ("pending", "Pending")]
        for i, (key, label) in enumerate(items):
            card = tk.Frame(bar, bg=theme["bg_card"], highlightthickness=1,
                             highlightbackground=theme["border"])
            card.pack(side="left", fill="x", expand=True, padx=(0, 12) if i < 2 else 0, ipady=8)

            value_lbl = tk.Label(card, text="0", font=(FONT_FAMILY, 18, "bold"),
                                  bg=theme["bg_card"], fg=theme["text_primary"])
            value_lbl.pack(anchor="w", padx=14, pady=(6, 0))
            tk.Label(card, text=label, font=(FONT_FAMILY, 9), bg=theme["bg_card"],
                     fg=theme["text_secondary"]).pack(anchor="w", padx=14, pady=(0, 6))

            self.stat_cards[key] = value_lbl

    def _build_task_area(self, parent):
        theme = self.theme
        container = tk.Frame(parent, bg=theme["bg_app"])
        container.grid(row=2, column=0, sticky="nsew", padx=24, pady=(0, 20))
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(container, bg=theme["bg_app"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        self.list_frame = tk.Frame(self.canvas, bg=theme["bg_app"])
        self.list_window = self.canvas.create_window((0, 0), window=self.list_frame, anchor="nw")

        self.list_frame.bind(
            "<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", self._on_canvas_resize)

        # mouse-wheel scrolling (Windows/Mac use <MouseWheel>, Linux uses Button-4/5)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>", lambda e: self.canvas.yview_scroll(1, "units"))

    def _on_canvas_resize(self, event):
        """Keep the inner list frame the same width as the canvas (responsive)."""
        self.canvas.itemconfig(self.list_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ------------------------------------------------------------------
    # TASK LIST RENDERING
    # ------------------------------------------------------------------
    def refresh_task_list(self):
        """Re-render the task list based on filter, category, search and sort."""
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        filtered = self._get_filtered_tasks()
        pending = self._sort_tasks([t for t in filtered if not t["completed"]])
        completed = self._sort_tasks([t for t in filtered if t["completed"]])

        show_pending = self.current_filter in ("all", "pending")
        show_completed = self.current_filter in ("all", "completed")

        if show_pending:
            self._render_section("\U0001F4CB Pending", pending)
        if show_completed:
            self._render_section("\u2705 Completed", completed, completed_section=True)

        if not pending and not completed:
            tk.Label(self.list_frame, text='No tasks found. Click "+ Add New Task" to get started.',
                     font=(FONT_FAMILY, 11), bg=self.theme["bg_app"], fg=self.theme["text_muted"]
                     ).pack(pady=60)

        self._update_stats()
        self._update_nav_styles()
        self.after(10, lambda: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

    def _get_filtered_tasks(self):
        """Apply category + search filters (the pending/completed split happens separately)."""
        tasks = self.tasks
        if self.current_category != "All":
            tasks = [t for t in tasks if t["category"] == self.current_category]
        if self.search_query:
            q = self.search_query.lower()
            tasks = [t for t in tasks if q in t["title"].lower()]
        return tasks

    def _sort_tasks(self, tasks):
        if self.sort_mode == "Due Date":
            return sorted(tasks, key=lambda t: t["due_date"] or "9999-99-99")
        elif self.sort_mode == "Priority":
            return sorted(tasks, key=lambda t: PRIORITY_ORDER.get(t["priority"], 3))
        else:  # "Newest"
            return sorted(tasks, key=lambda t: t["id"], reverse=True)

    def _render_section(self, title, tasks, completed_section=False):
        theme = self.theme
        tk.Label(self.list_frame, text=f"{title}  ({len(tasks)})", font=(FONT_FAMILY, 11, "bold"),
                 bg=theme["bg_app"], fg=theme["text_secondary"]).pack(anchor="w", pady=(8, 6))

        if not tasks:
            tk.Label(self.list_frame, text="Nothing here.", font=(FONT_FAMILY, 9, "italic"),
                     bg=theme["bg_app"], fg=theme["text_muted"]
                     ).pack(anchor="w", pady=(0, 10), padx=4)
            return

        for task in tasks:
            self._render_task_row(task, completed_section)

    def _render_task_row(self, task, completed_section):
        theme = self.theme
        card_bg = theme["bg_card_done"] if completed_section else theme["bg_card"]

        card = tk.Frame(self.list_frame, bg=card_bg, highlightthickness=1,
                         highlightbackground=theme["border"])
        card.pack(fill="x", pady=5)
        card.grid_columnconfigure(1, weight=1)

        # ---- checkbox ----
        check_var = tk.BooleanVar(value=task["completed"])
        chk = tk.Checkbutton(card, variable=check_var, bg=card_bg, activebackground=card_bg,
                              command=lambda: self.toggle_complete(task["id"]),
                              fg=theme["accent"], selectcolor=card_bg, bd=0,
                              highlightthickness=0, cursor="hand2")
        chk.grid(row=0, column=0, rowspan=3, padx=(12, 6), pady=10, sticky="n")

        # ---- title (strikethrough if completed) ----
        title_font = tkfont.Font(family=FONT_FAMILY, size=11, weight="bold",
                                  overstrike=1 if task["completed"] else 0)
        title_color = theme["text_muted"] if task["completed"] else theme["text_primary"]
        tk.Label(card, text=task["title"], font=title_font, bg=card_bg, fg=title_color,
                 anchor="w").grid(row=0, column=1, sticky="w", padx=(0, 8), pady=(10, 0))

        # ---- description (truncated) ----
        if task.get("description"):
            desc_text = task["description"]
            if len(desc_text) > 90:
                desc_text = desc_text[:90] + "\u2026"
            tk.Label(card, text=desc_text, font=(FONT_FAMILY, 9), bg=card_bg,
                     fg=theme["text_secondary"], anchor="w", justify="left"
                     ).grid(row=1, column=1, sticky="w", padx=(0, 8))

        # ---- meta row: due date, category badge, priority, overdue badge ----
        meta = tk.Frame(card, bg=card_bg)
        meta.grid(row=2, column=1, sticky="w", pady=(4, 10))

        if task.get("due_date"):
            tk.Label(meta, text=f"\U0001F4C5 {task['due_date']}", font=(FONT_FAMILY, 8, "bold"
                     if is_overdue(task) else "normal"),
                     bg=card_bg, fg=theme["text_primary"] if is_overdue(task) else theme["text_secondary"]
                     ).pack(side="left", padx=(0, 10))

        self._badge(meta, task["category"], theme["accent_soft"], theme["accent"]).pack(side="left", padx=(0, 8))

        p_text, p_color = self._priority_style(task["priority"])
        tk.Label(meta, text=p_text, font=(FONT_FAMILY, 8, "bold"), bg=card_bg, fg=p_color
                 ).pack(side="left", padx=(0, 8))

        if is_overdue(task):
            self._badge(meta, "\u26A0 OVERDUE", theme["danger_bg"], theme["danger_text"]).pack(side="left")

        # ---- action buttons ----
        actions = tk.Frame(card, bg=card_bg)
        actions.grid(row=0, column=2, rowspan=3, sticky="e", padx=10)

        tk.Button(actions, text="\u270E", command=lambda: self.open_edit_dialog(task["id"]),
                  bg=card_bg, fg=theme["text_secondary"], relief="flat", bd=0,
                  font=(FONT_FAMILY, 11), cursor="hand2", activebackground=card_bg
                  ).pack(side="left", padx=4)

        tk.Button(actions, text="\U0001F5D1", command=lambda: self.delete_task(task["id"]),
                  bg=card_bg, fg=theme["text_secondary"], relief="flat", bd=0,
                  font=(FONT_FAMILY, 11), cursor="hand2", activebackground=card_bg
                  ).pack(side="left", padx=4)

    def _badge(self, parent, text, bg, fg):
        """A small pill-style label used for category / overdue tags."""
        return tk.Label(parent, text=text, font=(FONT_FAMILY, 8, "bold"), bg=bg, fg=fg, padx=8, pady=2)

    def _priority_style(self, priority):
        """Map priority to a (text, color) pair using only grayscale shades."""
        theme = self.theme
        colors = {
            "High": theme["text_primary"],     # darkest / boldest
            "Medium": theme["text_secondary"],
            "Low": theme["text_muted"],         # lightest
        }
        return f"\u25CF {priority}", colors.get(priority, theme["text_secondary"])

    # ------------------------------------------------------------------
    # TASK ACTIONS (toggle complete / delete / filter / sort / search)
    # ------------------------------------------------------------------
    def toggle_complete(self, task_id):
        for t in self.tasks:
            if t["id"] == task_id:
                t["completed"] = not t["completed"]
                break
        save_tasks(self.tasks)
        self.refresh_task_list()

    def delete_task(self, task_id):
        task = next((t for t in self.tasks if t["id"] == task_id), None)
        if not task:
            return
        if messagebox.askyesno("Delete Task", f"Delete '{task['title']}'? This cannot be undone."):
            self.tasks = [t for t in self.tasks if t["id"] != task_id]
            save_tasks(self.tasks)
            self.refresh_task_list()

    def set_filter(self, key):
        self.current_filter = key
        self.refresh_task_list()

    def set_category(self, category):
        self.current_category = category
        self.refresh_task_list()

    def _on_sort_change(self, event=None):
        self.sort_mode = self.sort_var.get()
        self.refresh_task_list()

    def _on_search_change(self, *args):
        self.search_query = self.search_var.get().strip()
        self.refresh_task_list()

    def _update_stats(self):
        total = len(self.tasks)
        completed = len([t for t in self.tasks if t["completed"]])
        pending = total - completed
        percent = int((completed / total) * 100) if total else 0

        self.stat_cards["total"].config(text=str(total))
        self.stat_cards["completed"].config(text=str(completed))
        self.stat_cards["pending"].config(text=str(pending))

        self.progress_bar["value"] = percent
        self.progress_label.config(text=f"{percent}% complete")

    def _update_nav_styles(self):
        """Highlight whichever VIEW / CATEGORY button is currently active."""
        theme = self.theme
        for key, btn in self.nav_buttons.items():
            active = (key == self.current_filter)
            btn.config(bg=theme["accent_soft"] if active else theme["bg_sidebar"],
                       fg=theme["accent"] if active else theme["text_secondary"],
                       font=(FONT_FAMILY, 10, "bold" if active else "normal"))
        for key, btn in self.category_buttons.items():
            active = (key == self.current_category)
            btn.config(bg=theme["accent_soft"] if active else theme["bg_sidebar"],
                       fg=theme["accent"] if active else theme["text_secondary"],
                       font=(FONT_FAMILY, 10, "bold" if active else "normal"))

    # ------------------------------------------------------------------
    # DARK MODE
    # ------------------------------------------------------------------
    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.theme = DARK_THEME if self.dark_mode else LIGHT_THEME
        self._rebuild_ui()

    def _rebuild_ui(self):
        """Destroy and rebuild the whole UI so every widget picks up the new theme."""
        for widget in self.winfo_children():
            widget.destroy()
        self.configure(bg=self.theme["bg_app"])
        self._configure_ttk_styles()
        self._build_layout()
        self.refresh_task_list()

    # ------------------------------------------------------------------
    # ADD / EDIT TASK DIALOG
    # ------------------------------------------------------------------
    def open_add_dialog(self):
        self._open_task_form(task=None)

    def open_edit_dialog(self, task_id):
        task = next((t for t in self.tasks if t["id"] == task_id), None)
        if task:
            self._open_task_form(task=task)

    def _open_task_form(self, task):
        theme = self.theme
        is_edit = task is not None

        dialog = tk.Toplevel(self)
        dialog.title("Edit Task" if is_edit else "Add New Task")
        dialog.geometry("420x540")
        dialog.configure(bg=theme["bg_app"])
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()

        # center the dialog over the main window
        self.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() // 2) - 210
        y = self.winfo_y() + (self.winfo_height() // 2) - 270
        dialog.geometry(f"+{x}+{y}")

        pad = {"padx": 24}

        tk.Label(dialog, text="Edit Task" if is_edit else "Add New Task",
                 font=(FONT_FAMILY, 14, "bold"), bg=theme["bg_app"], fg=theme["text_primary"]
                 ).pack(anchor="w", pady=(20, 16), **pad)

        # ---- title ----
        tk.Label(dialog, text="Task Title", font=(FONT_FAMILY, 9, "bold"),
                 bg=theme["bg_app"], fg=theme["text_secondary"]).pack(anchor="w", **pad)
        title_entry = tk.Entry(dialog, font=(FONT_FAMILY, 10), bg=theme["bg_input"],
                                fg=theme["text_primary"], relief="flat", bd=6,
                                highlightthickness=1, highlightbackground=theme["border"],
                                insertbackground=theme["text_primary"])
        title_entry.pack(fill="x", pady=(4, 14), **pad)

        # ---- description ----
        tk.Label(dialog, text="Description", font=(FONT_FAMILY, 9, "bold"),
                 bg=theme["bg_app"], fg=theme["text_secondary"]).pack(anchor="w", **pad)
        desc_box = tk.Text(dialog, font=(FONT_FAMILY, 10), height=4, bg=theme["bg_input"],
                            fg=theme["text_primary"], relief="flat", bd=6,
                            highlightthickness=1, highlightbackground=theme["border"],
                            insertbackground=theme["text_primary"], wrap="word")
        desc_box.pack(fill="x", pady=(4, 14), **pad)

        # ---- due date ----
        tk.Label(dialog, text="Due Date (YYYY-MM-DD)", font=(FONT_FAMILY, 9, "bold"),
                 bg=theme["bg_app"], fg=theme["text_secondary"]).pack(anchor="w", **pad)
        date_entry = tk.Entry(dialog, font=(FONT_FAMILY, 10), bg=theme["bg_input"],
                               fg=theme["text_primary"], relief="flat", bd=6,
                               highlightthickness=1, highlightbackground=theme["border"],
                               insertbackground=theme["text_primary"])
        date_entry.pack(fill="x", pady=(4, 14), **pad)

        # ---- category + priority (side by side) ----
        row = tk.Frame(dialog, bg=theme["bg_app"])
        row.pack(fill="x", **pad)

        cat_col = tk.Frame(row, bg=theme["bg_app"])
        cat_col.pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.Label(cat_col, text="Category", font=(FONT_FAMILY, 9, "bold"),
                 bg=theme["bg_app"], fg=theme["text_secondary"]).pack(anchor="w")
        cat_var = tk.StringVar(value=task["category"] if is_edit else CATEGORIES[0])
        ttk.Combobox(cat_col, textvariable=cat_var, values=CATEGORIES, state="readonly",
                     font=(FONT_FAMILY, 10)).pack(fill="x", pady=(4, 0))

        pri_col = tk.Frame(row, bg=theme["bg_app"])
        pri_col.pack(side="left", fill="x", expand=True, padx=(8, 0))
        tk.Label(pri_col, text="Priority", font=(FONT_FAMILY, 9, "bold"),
                 bg=theme["bg_app"], fg=theme["text_secondary"]).pack(anchor="w")
        pri_var = tk.StringVar(value=task["priority"] if is_edit else PRIORITIES[1])
        ttk.Combobox(pri_col, textvariable=pri_var, values=PRIORITIES, state="readonly",
                     font=(FONT_FAMILY, 10)).pack(fill="x", pady=(4, 0))

        # ---- prefill values when editing ----
        if is_edit:
            title_entry.insert(0, task["title"])
            desc_box.insert("1.0", task.get("description", ""))
            date_entry.insert(0, task.get("due_date", ""))

        error_lbl = tk.Label(dialog, text="", font=(FONT_FAMILY, 8, "bold"),
                              bg=theme["bg_app"], fg=theme["text_primary"])
        error_lbl.pack(anchor="w", pady=(10, 0), **pad)

        btn_row = tk.Frame(dialog, bg=theme["bg_app"])
        btn_row.pack(fill="x", pady=(16, 20), **pad)

        def on_save():
            title_val = title_entry.get().strip()
            desc_val = desc_box.get("1.0", "end").strip()
            date_val = date_entry.get().strip()

            if not title_val:
                error_lbl.config(text="\u26A0 Task title is required.")
                return
            if date_val and not is_valid_date(date_val):
                error_lbl.config(text="\u26A0 Due date must be in YYYY-MM-DD format.")
                return

            if is_edit:
                task["title"] = title_val
                task["description"] = desc_val
                task["due_date"] = date_val
                task["category"] = cat_var.get()
                task["priority"] = pri_var.get()
            else:
                self.tasks.append({
                    "id": generate_task_id(self.tasks),
                    "title": title_val,
                    "description": desc_val,
                    "due_date": date_val,
                    "category": cat_var.get(),
                    "priority": pri_var.get(),
                    "completed": False,
                    "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })

            save_tasks(self.tasks)
            dialog.destroy()
            self.refresh_task_list()

        title_entry.bind("<Return>", lambda e: on_save())
        date_entry.bind("<Return>", lambda e: on_save())
        dialog.bind("<Escape>", lambda e: dialog.destroy())

        tk.Button(btn_row, text="Cancel", command=dialog.destroy,
                  bg=theme["bg_app"], fg=theme["text_secondary"], relief="flat",
                  font=(FONT_FAMILY, 10), bd=1, padx=18, pady=8,
                  highlightbackground=theme["border"], cursor="hand2"
                  ).pack(side="right", padx=(8, 0))

        tk.Button(btn_row, text="Save Task", command=on_save,
                  bg=theme["accent"], fg=theme["accent_text"], relief="flat",
                  font=(FONT_FAMILY, 10, "bold"), bd=0, padx=18, pady=8, cursor="hand2"
                  ).pack(side="right")

        title_entry.focus_set()


# ====================================================================
# 4. ENTRY POINT
# ====================================================================
if __name__ == "__main__":
    app = SmartTaskManager()
    app.mainloop()
