"""
Task Manager CLI
A robust command-line task manager with priorities, deadlines, and categories
This application is built with zero external dependencies
"""

import json, os, sys
from datetime import datetime
from typing import Dict, List, Optional, Tuple

# --- ANSI Color Codes for Terminal Output ---
class Colors:
    """A utility class to hold ANSI color codes for terminal output styling"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    CYAN = '\033[96m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    RESET = '\033[0m'

    @staticmethod
    def get_priority_color(priority: str) -> str:
        """REturns the appropriate color based on task priority"""
        if priority.lower() == 'high': return Colors.RED
        if priority.lower() == 'medium': return Colors.YELLOW
        return Colors.BLUE # Low priority

# --- Task Class ---
class Task:
    """
    Represents a single task item with its metadata
    
    Attributes:
        id (int): Unique identifier for the task
        title (str): The description of the task
        priority (str): Priority level ('High', 'Medium', 'Low')
        category (str): A category to group the task
        deadline (str, optional): A due date in 'YYYY-MM-DD' format
        created_at (str): ISO format timestamp of when the task was created
        completed (bool): The completion status of the task
        completed_at (str, optional): ISO format timestamp of when the task was completed
    """

    def __init__(self, task_id: int, title: str, priority: str = 'Low', category: str = 'General', deadline: Optional[str] = None):
        """Initializes a new Task object"""
    
        self.id = task_id
        self.title = title
        self.priority = priority
        self.category = category
        self.deadline = deadline
        self.created_at = datetime.now().isoformat()
        self.completed = False
        self.completed_at = None
    
    def mark_completed(self, status: bool = True):
        """Marks the task's completion status and records the completion time."""
        self.completed = status
        self.completed_at = datetime.now().isoformat() if status else None

    def to_dict(self) -> Dict:
        """Converts Task object to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'title': self.title,
            'priority': self.priority,
            'category': self.category,
            'deadline': self.deadline,
            'created_at': self.created_at,
            'completed': self.completed,
            'completed_at': self.completed_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Task':
        """Creates a Task object from a dictionary"""
        task = cls(
            data['id'], 
            data['title'],
            data.get('priority', 'Low'),
            data.get('category', 'General'),
            data.get('deadline', None)
        )
        task.created_at = data.get('created_at', datetime.now().isoformat())
        task.completed = data.get('completed', False)
        task.completed_at = data.get('completed_at', None)
        return task
    
    def __str__(self) -> str:
        """Returns a color-coded, formatted string representation of the task"""
        status = f"{Colors.GREEN}✅ DONE{Colors.RESET}" if self.completed else f"{Colors.RED}⏳ TODO{Colors.RESET}"
        p_color = Colors.get_priority_color(self.priority)
        priority = f"{p_color}[{self.priority}]{Colors.RESET}"
        deadline = f" | {Colors.YELLOW}📆 {self.deadline}{Colors.RESET}" if self.deadline else ""
        cat = f"[{Colors.CYAN}{self.category}{Colors.RESET}]"

        # Dim the title if the task is completed to simulate strikethrough
        title_style = Colors.BOLD if not self.completed else "\033[2m"

        return (f"{Colors.BOLD}{self.id}.{Colors.RESET} {status} "
                f"{priority} {cat} {title_style}{self.title}{Colors.RESET}{deadline}")

# --- Task Manager Class ---
class TaskManager:
    """Manages a collection of tasks, handling file I/O and core logic"""

    def __init__(self, filename: str = 'tasks.json'):
        """Initializes the TaskManager, loading tasks from the specified file""" 
        self.filename = filename
        self.tasks: List[Task] = []
        self.load_tasks()

    def load_tasks(self) -> None:
        """Loads tasks from the JSON file into memory"""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    self.tasks = [Task.from_dict(task_data) for task_data in data]
            else:
                self.tasks = []
        except (json.JSONDecodeError, IOError) as e:
            print(f"{Colors.RED}Error saving tasks: {e}{Colors.RESET}")
            self.tasks = []

    def save_tasks(self) -> None:
        """Saves the current list of tasks to the JSON file"""
        try:
            tasks_data = [task.to_dict() for task in self.tasks]
            with open(self.filename, 'w', encoding='utf-8') as file:
                json.dump(tasks_data, file, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"{Colors.RED}Error saving tasks: {e}{Colors.RESET}")

    def get_next_id(self) -> int:
        """Calculates the next available ID for a new task"""
        if not self.tasks:
            return 1
        return max(task.id for task in self.tasks) + 1
    
    def add_task(self, title: str, priority: str, category: str, deadline: Optional[str]) -> Task:
        """Adds a new task to the list and saves it"""
        task_id = self.get_next_id()
        new_task = Task(task_id, title, priority, category, deadline)
        self.tasks.append(new_task)
        self.save_tasks()
        return new_task
    
    def find_task(self, task_id: int) -> Optional[Task]:
        """Finds a task by its ID"""
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def remove_task(self, task_id: int) -> bool:
        """Removes a task by its ID and saves the changes"""
        task = self.find_task(task_id)
        if task:
            self.tasks.remove(task)
            self.save_tasks()
            return True
        return False
    
    def toggle_task_status(self, task_id: int, status: bool) -> bool:
        """Sets a task's completion status (done/undone)"""
        task = self.find_task(task_id)
        if task:
            task.mark_completed(status)
            self.save_tasks()
            return True
        return False
    
    def edit_task(self, task_id: int, new_title: str) -> bool:
        """Updates the title of an existing task"""
        task = self.find_task(task_id)
        if task:
            task.title = new_title
            self.save_tasks()
            return True
        return False

    def search_tasks(self, query: str) -> List[Task]:
        """Searches for tasks where the query matches the title or category"""
        query_lower = query.lower()
        return [t for t in self.tasks if query_lower in t.title.lower() or query_lower in t.category.lower()]

    def get_filtered_tasks(self, filter_by: str = 'all') -> List[Task]:
        """Returns a list of tasks based on a filter ('all', 'done', 'todo')"""
        if filter_by == 'done':
            return [t for t in self.tasks if t.completed]
        elif filter_by == 'todo':
            return [t for t in self.tasks if not t.completed]
        return self.tasks

    def clear_all(self) -> None:
        """Deletes all tasks"""
        self.tasks = []
        self.save_tasks()
    
# --- CLI Handler Class ---
class CLIHandler:
    """Handles parsing command-line arguments and executing the corresponding commands"""

    def __init__(self, task_manager: TaskManager):
        """Initializes the CLIHandler with a TaskManager instance"""
        self.tm = task_manager

    def show_help(self) -> None:
       """Displays the detailed help message for the application"""
       print(f"""
{Colors.HEADER}Task Manager CLI{Colors.RESET}
================
A dependency-free CLI for managing your daily tasks

{Colors.BOLD}Usage:{Colors.RESET}
  python {os.path.basename(__file__)} [command] [arguments]

{Colors.BOLD}Commands:{Colors.RESET}
  {Colors.GREEN}add{Colors.RESET} <title> [-p P] [-c C] [-d D]  Add a new task.
    -p: Priority (High, Medium, Low). Default: Low.
    -c: Category name. Default: General.
    -d: Deadline in YYYY-MM-DD format.
  
  {Colors.GREEN}list{Colors.RESET} [all|done|todo]           Show tasks. Default: all.
  {Colors.GREEN}done{Colors.RESET} <id>                      Mark a task as completed.
  {Colors.GREEN}undone{Colors.RESET} <id>                    Mark a task as not completed.
  {Colors.GREEN}edit{Colors.RESET} <id> <new title>          Update a task's title.
  {Colors.GREEN}search{Colors.RESET} <keyword>               Search tasks by title or category.
  {Colors.GREEN}remove{Colors.RESET} <id>                    Delete a task by its ID.
  {Colors.GREEN}clear{Colors.RESET}                          Delete ALL tasks permanently.
  {Colors.GREEN}help{Colors.RESET}                           Show this help message.

{Colors.BOLD}Examples:{Colors.RESET}
  python {os.path.basename(__file__)} add "Fix the main bug" -p High -c Work
  python {os.path.basename(__file__)} add "Review PR #123" -p Medium -c Work -d 2026-02-15
  python {os.path.basename(__file__)} list todo
  python {os.path.basename(__file__)} done 1
""")

    def _parse_flags(self, args: List[str]) -> Tuple[str, str, str, Optional[str]]:
        """A simple manual parser to extract title and flags (-p, -c, -d) from arguments"""
        # Default values
        priority, category, deadline = 'Low', 'General', None
        
        title_parts = []
        i = 0
        while i < len(args):
            arg = args[i]
            if arg == '-p' and i + 1 < len(args):
                # Capitalize to ensure consistency (e.g., 'high' -> 'High')
                priority = args[i+1].capitalize()
                i += 2
            elif arg == '-c' and i + 1 < len(args):
                category = args[i+1]
                i += 2
            elif arg == '-d' and i + 1 < len(args):
                deadline = args[i+1]
                i += 2
            else:
                title_parts.append(arg)
                i += 1
                
        title = " ".join(title_parts)
        return title, priority, category, deadline
    
    def handle_add(self, args: List[str]) -> None:
        """Handles the 'add' command"""
        if not args:
            print(f"{Colors.RED}Error: Missing task title.{Colors.RESET} Use 'help' for details.")
            return
        
        title, priority, category, deadline = self._parse_flags(args)
        
        if not title:
             print(f"{Colors.RED}Error: Task title cannot be empty.{Colors.RESET}")
             return

        if priority.capitalize() not in ['High', 'Medium', 'Low']:
            print(f"{Colors.RED}Error: Invalid priority '{priority}'. Use High, Medium, or Low.{Colors.RESET}")
            return

        task = self.tm.add_task(title, priority.capitalize(), category, deadline)
        print(f"{Colors.GREEN}✅ Task added!{Colors.RESET} (ID: {task.id})")

    def handle_list(self, args: List[str]) -> None:
        """Handles the 'list' command with optional filtering"""
        filter_mode = args[0].lower() if args else 'all'
        if filter_mode not in ['all', 'done', 'todo']:
            print(f"{Colors.RED}Error: Invalid filter '{filter_mode}'. Use 'all', 'done', or 'todo'.{Colors.RESET}")
            return

        tasks = self.tm.get_filtered_tasks(filter_mode)

        if not tasks:
            print(f"\nNo '{filter_mode}' tasks found.")
            return

        print(f"\n{Colors.HEADER}📋 Your Tasks ({filter_mode.capitalize()}):{Colors.RESET}")
        print("-" * 70)
        
        # Sort by completion status (incomplete first), then by priority level.
        priority_order = {'High': 0, 'Medium': 1, 'Low': 2}
        tasks.sort(key=lambda t: (t.completed, priority_order.get(t.priority, 3)))

        for task in tasks:
            print(task)
        print("-" * 70)

    def handle_status(self, args: List[str], completed: bool) -> None:
        """Handles 'done' and 'undone' commands"""
        if not args:
            print(f"{Colors.RED}Error: Please provide a task ID.{Colors.RESET}")
            return
        try:
            task_id = int(args[0])
            if self.tm.toggle_task_status(task_id, completed):
                action = "completed" if completed else "pending"
                print(f"{Colors.GREEN}Task {task_id} marked as {action}.{Colors.RESET}")
            else:
                print(f"{Colors.RED}Error: Task with ID {task_id} not found.{Colors.RESET}")
        except ValueError:
            print(f"{Colors.RED}Error: Invalid ID. Please provide a number.{Colors.RESET}")

    def handle_search(self, args: List[str]) -> None:
        """Handles the 'search' command"""
        if not args:
            print(f"{Colors.RED}Error: Please provide a search keyword.{Colors.RESET}")
            return
        query = " ".join(args)
        results = self.tm.search_tasks(query)
        
        print(f"\n{Colors.HEADER}🔍 Search results for '{query}':{Colors.RESET}")
        print("-" * 70)
        if not results:
            print("No matching tasks found.")
        else:
            for task in results:
                print(task)
        print("-" * 70)

    def handle_edit(self, args: List[str]) -> None:
        """Handles the 'edit' command"""
        if len(args) < 2:
            print(f"{Colors.RED}Error: Incorrect usage. Use: edit <id> <new title>{Colors.RESET}")
            return
        try:
            task_id = int(args[0])
            new_title = " ".join(args[1:])
            if self.tm.edit_task(task_id, new_title):
                print(f"{Colors.GREEN}Task {task_id} title updated.{Colors.RESET}")
            else:
                print(f"{Colors.RED}Error: Task with ID {task_id} not found.{Colors.RESET}")
        except ValueError:
            print(f"{Colors.RED}Error: Invalid ID. Please provide a number.{Colors.RESET}")

    
    def handle_remove(self, args: List[str]) -> None:
        """Handles the 'remove' command"""
        if not args:
            print(f"{Colors.RED}Error: Please provide a task ID to remove.{Colors.RESET}")
            return
        try:
            task_id = int(args[0])
            if self.tm.remove_task(task_id):
                print(f"{Colors.GREEN}🗑️ Task {task_id} removed.{Colors.RESET}")
            else:
                print(f"{Colors.RED}Error: Task with ID {task_id} not found.{Colors.RESET}")
        except ValueError:
            print(f"{Colors.RED}Error: Invalid ID. Please provide a number.{Colors.RESET}")
    

    def handle_clear(self, args: List[str]) -> None:
        """Handles the 'clear' command with confirmation"""
        # The args parameter is unused but kept for consistent command handler signature
        if not self.tm.tasks:
            print("No tasks to clear.")
            return

        confirm = input(f"{Colors.YELLOW}Are you sure you want to remove ALL tasks? This is permanent. (y/n): {Colors.RESET}")
        if confirm.lower() == 'y':
            self.tm.clear_all()
            print(f"{Colors.GREEN}✅ All tasks have been cleared.{Colors.RESET}")
        else:
            print("Clear operation cancelled.")

    def run(self, argv: List[str]) -> None:
        """The main entry point for the CLI, parsing and dispatching commands"""
        if len(argv) < 2 or argv[1].lower() in ['-h', '--help', 'help']:
            self.show_help()
            return

        command = argv[1].lower()
        args = argv[2:]

        # A dictionary to map command strings to their handler methods
        commands = {
            'add': self.handle_add,
            'list': self.handle_list,
            'done': lambda a: self.handle_status(a, True),
            'undone': lambda a: self.handle_status(a, False),
            'edit': self.handle_edit,
            'search': self.handle_search,
            'remove': self.handle_remove,
            'clear': self.handle_clear,
        }

        handler = commands.get(command)
        if handler:
            handler(args)
        else:
            print(f"{Colors.RED}Unknown command: '{command}'{Colors.RESET}")
            self.show_help()

def main():
    """Main function to run the Task Manager application"""
    # This line enables ANSI color support on Windows command prompt
    os.system('') 
    
    manager = TaskManager()
    cli = CLIHandler(manager)
    cli.run(sys.argv)

if __name__ == "__main__":
    main()