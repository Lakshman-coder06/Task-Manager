# Smart Task Manager

A modern, minimal To-Do List desktop app built with Python's built-in
Tkinter library. Clean dashboard layout, limited color palette
(White / Black / Grey / Light Blue), and zero external dependencies.

## How to Run

1. Make sure Python 3 is installed (Tkinter ships with it by default
   on Windows and macOS; on Linux you may need `sudo apt install
   python3-tk`).
2. Open a terminal in this folder.
3. Run:

   ```
   python main.py
   ```

That's it — no `pip install` required.

## Project Structure

```
task_manager/
│── main.py        # the entire application (well-commented)
│── tasks.json      # your tasks are saved here automatically
│── assets/         # reserved for future icons/images
```

## Features

- **Add / Edit / Delete tasks** — title, description, due date,
  category, and priority.
- **Categories** — Work, Personal, Study, Important.
- **Priority levels** — High, Medium, Low.
- **Mark complete** — checkbox moves a task into the Completed
  section automatically.
- **Search** — live filter by task title as you type.
- **Filter** — All / Pending / Completed, plus per-category.
- **Sort** — by Due Date, Priority, or Newest first.
- **Deadline reminders** — overdue tasks get an "OVERDUE" tag.
- **Progress tracker** — completion percentage with a progress bar.
- **Statistics** — total, completed, and pending task counts.
- **Dark mode** — toggle from the sidebar; all colors stay within
  the White / Black / Grey / Light Blue palette.
- **Data persistence** — everything is saved to `tasks.json`
  automatically, no database needed.
- **Resizable window** — the layout adapts as you resize the app.

## Notes for Beginners

`main.py` is organized into four clearly commented sections:

1. Constants & configuration (colors, categories, priorities)
2. Data layer (loading/saving `tasks.json`)
3. The `SmartTaskManager` class (all the UI and logic, broken into
   small, single-purpose methods)
4. The entry point that launches the app

Feel free to open `main.py` and tweak colors, fonts, or add your own
features — every section is labeled to make it easy to find your way
around.
