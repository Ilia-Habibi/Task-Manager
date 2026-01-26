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
    
class CLIHandler:
    """Handles command-line interface operations"""

    def __init__(self, task_manager: TaskManager):
        """
        Initialize CLI handler

        Args:
            task_manager: TaskManager instance
        """
        self.task_manager = task_manager

    def show_help(self) -> None:
        """Display help message with available commands"""
        help_text = """
Task Manager CLI - Help
=======================
Commands:
  add <description>    Add a new task
  list                 Show all tasks
  remove <id>          Remove a task by ID
  clear                Remove all tasks
  help                 Show this help message
  exit                 Exit the program

Examples:
  python task_manager.py add "Buy groceries"
  python task_manager.py list
  python task_manager.py remove 3
  python task_manager.py clear
"""
        print(help_text)

    def handle_add(self, title: str) -> None:
        """Handle add command"""
        if not title:
            print("Error: Task description cannot be empty")
            return
        
        task = self.task_manager.add_task(title)
        print(f"✅ Task added successfully! (ID: {task.id})")

    def handle_list(self) -> None:
        """Handle list command"""
        self.task_manager.list_tasks()

    def handle_remove(self, task_id_str: str) -> None:
        """Handle remove command"""
        try:
            task_id = int(task_id_str)
        except ValueError:
            print(f"Error: '{task_id_str}' is not a valid task ID")
            return

        if self.task_manager.remove_task(task_id):
            print(f"✅ Task {task_id} removed seccessfully")
        else:
            print(f"❌ Task {task_id} not found") 

    def handle_clear(self) -> None:
        """Handle clear command"""
        if not self.task_manager.tasks:
            print("No tasks to clear")
            return
        
        confirm = input("Are you sure you want to remove ALL tasks? (y/n): ")
        if confirm.lower() == 'y':
            self.task_manager.clear_all()
            print("✅ All tasks removed")
        else:
            print("Clear operation cancelled")

    def parse_arguments(self, args: List[str]) -> None:
        """
        Parse command-line arguments
        
        Args:
            args: List of command-line arguments
        """
        if len(args) < 2:
            self.show_help()
            return
        
        command = args[1].lower()
        if command == 'add':
            if len(args) < 3:
                print("Error: Please provide a task description")
                return
            self.handle_add(' '.join(args[2:]))
        elif command == 'list':
            self.handle_list()
        elif command == 'remove':
            if len(args) < 3:
                print("Error: Please provide a task ID to remove")
                return
            self.handle_remove(args[2])
        elif command == 'clear':
            self.handle_clear()
        elif command == 'help':
            self.show_help()
        else:
            print(f"Error: Unknown command '{command}'")
            print("Type 'help' to see available commands")

def main():
    """Main entry point for thr application"""
    # Initialize task manager and CLI handler
    manager = TaskManager()
    cli = CLIHandler(manager)

    # Parse command-line arguments
    cli.parse_arguments(sys.argv)

if __name__ == "__main__":
    main()