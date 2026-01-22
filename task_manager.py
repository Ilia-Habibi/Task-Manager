"""
Task Manager CLI
A simple command-line task manager with local JSON storage
"""

import json, os
from datetime import datetime
from typing import Dict, List, Optional

class Task:
    """Represents a single task item"""

    def __init__(self, task_id: int, title: str):
        """
        Initialize a new task
        
        Args:
            task_id: Unique identifier for the task
            title: Description of the task
        """
    
        self.id = task_id
        self.title = title
        self.created_at = datetime.now().isoformat()
        self.completed = False

    def to_dict(self) -> Dict:
        """Convert task object to dictionary for JSON serialization"""
        return {
            'id': self.id,
            'title': self.title,
            'created_at': self.created_at,
            'completed': self.completed
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Task':
        """Create task object from dictionary data"""
        task = cls(data['id'], data['title'])
        task.created_at = data.get('created_at', datetime.now().isoformat())
        task.completed = data.get('completed', False)
        return task
    
    def __str__(self) -> str:
        """String representation of the task"""
        status = "✅" if self.completed else "⏳"
        return f"{self.id}. [{status}] {self.title}"

class TaskManager:
    """Manages a collection of tasks with file persistence"""

    def __init__(self, filename: str = 'tasks.json'):
        """
        Initialize the task manager
        
        Args:
            filename: JSON file for storing tasks
        """ 
        self.filename = filename
        self.tasks: List[Task] = []
        self.load_tasks()

    def load_tasks(self) -> None:
        """Load tasks from JSON file"""
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r', encoding='utf-8') as file:
                    data = json.load(file)
                    self.tasks = [Task.from_dict(task_data) for task_data in data]
            else:
                self.tasks = []
        except (json.JSONDecodeError, IOError) as e:
            print(f"Error loading tasks: {e}")
            self.tasks = []

    def save_tasks(self) -> None:
        """Save tasks to JSON file"""
        try:
            tasks_data = [task.to_dict() for task in self.tasks]
            with open(self.filename, 'w', encoding='utf-8') as file:
                json.dump(tasks_data, file, indent=2, ensure_ascii=False)
        except IOError as e:
            print(f"Error saving tasks: {e}")

    def get_next_id(self) -> int:
        """Get the next available task ID"""
        if not self.tasks:
            return 1
        return max(task.id for task in self.tasks) + 1
    
    def add_task(self, title: str) -> Task:
        """
        Add a new task
        
        Args:
            title: Task description

        Returns:
            The created Task object
        """
        task_id = self.get_next_id()
        new_task = Task(task_id, title)
        self.tasks.append(new_task)
        self.save_tasks()
        return new_task
    
    def list_tasks(self) -> None:
        """Display all tasks"""
        if not self.tasks:
            print("No tasks found. Add a task using 'add' command.")
            return
        
        print(f"\n📋 Your Tasks ({len(self.tasks)} total):")
        print("-" * 40)
        for task in self.tasks:
            print(task)
        print("-" * 40)

    def remove_task(self, task_id: int) -> bool:
        """
        Remove a task by ID

        Args:
            task_id: ID of the task to remove

        Returns:
            True if the task was removed, False if not found
        """
        temp_count = len(self.tasks)
        self.tasks = [task for task in self.tasks if task.id != task_id]

        if len(self.tasks) < temp_count:
            self.save_tasks()
            return True
        return False
    
    def find_task(self, task_id: int) -> Optional[Task]:
        """
        Find a task by ID

        Args:
            task_id: ID of the task to find

        Returns:
            Task object if found, None otherwise
        """
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None
    
    def clear_all(self) -> bool:
        """
        Remove all tasks

        Returns:
            True if tasks were cleared
        """
        self.tasks = []
        self.save_tasks()
        return True
    
