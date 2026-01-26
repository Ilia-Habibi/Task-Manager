# Task Manager CLI 🚀

A robust, object-oriented command-line task manager written in Python. It features priority levels, categories, deadlines, and colored terminal output, all while using **only standard libraries** (zero external dependencies).

This project is designed to be a powerful yet lightweight tool for developers and anyone who prefers working in the terminal.

## ✨ Features

- **✅ Advanced Task Management**: Add, remove, edit, and list tasks.
- **🎨 Visual Priority & Status**: Colored terminal output for status (`TODO`/`DONE`) and priorities (`High`/`Medium`/`Low`).
- **🏷️ Rich Metadata**: Add tasks with **Priority** (`-p`), **Category** (`-c`), and **Deadlines** (`-d`).
- **🔍 Search & Filter**: Easily search tasks by keyword or filter the list by status (`todo`/`done`/`all`).
- **💾 Persistent Storage**: All tasks are automatically saved to a local `tasks.json` file.
- **🛠️ Zero Dependencies**: Runs on any system with Python 3.6+ installed, no `pip install` required.
- **📚 Well-Documented**: Clean, object-oriented code with comprehensive docstrings.

## 📦 Installation

No installation needed! Just clone or download the repository.

1.  Ensure you have Python 3.6 or newer installed on your system.
2.  Run the script directly from your terminal.

## 💻 Usage

All commands are run from the terminal using the format `python task_manager.py [command] [arguments]`.

### 1. Adding Tasks
You can add a simple task or include optional metadata using flags.
```bash
# Add a simple task (defaults to Low priority, General category)
python task_manager.py add "Buy milk"

# Add a task with high priority and a category
python task_manager.py add "Fix the authentication bug" -p High -c "Project Phoenix"

# Add a task with all metadata
python task_manager.py add "Prepare for the team meeting" -p Medium -c Work -d 2026-02-01
```

### 2. Listing Tasks
View your tasks. By default, tasks are sorted by completion status (pending first) and then by priority (High first).

```bash
# Show all tasks
python task_manager.py list

# Show only pending (todo) tasks
python task_manager.py list todo

# Show only completed (done) tasks
python task_manager.py list done
```

### 3. Updating Task Status
Mark tasks as completed or revert them to pending.

```bash
# Mark task with ID 1 as 'Done'
python task_manager.py done 1

# Mark task with ID 1 as 'Todo' again
python task_manager.py undone 1
```

### 4. Editing and Searching

```bash
# Edit the title of task with ID 2
python task_manager.py edit 2 "A new and improved task title"

# Search for any tasks containing the word "bug" in their title or category
python task_manager.py search "bug"
```

### 5. Removing Tasks

```bash
# Remove a specific task by its ID
python task_manager.py remove 3

# Delete ALL tasks from the list (a confirmation prompt will appear)
python task_manager.py clear
```

### 6. Getting Help
To see the list of all commands and examples at any time:

```bash
python task_manager.py help
```

## 🏗️ Project Structure

-   `task_manager.py`: The main executable script containing all logic.
-   `Colors` class: A utility for managing ANSI color codes for terminal output.
-   `Task` class: The data model for a single task, handling all its properties.
-   `TaskManager` class: The core engine that manages the collection of tasks, including loading from and saving to the file.
-   `CLIHandler` class: Responsible for parsing command-line arguments and interfacing with the user.
-   `tasks.json`: The database file where tasks are stored in JSON format. This file is created automatically.

## 📝 License

This project is open-source. Feel free to use, modify, and distribute it.