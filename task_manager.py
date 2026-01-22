"""
Task Manager CLI
A simple command-line task manager with local JSON storage
"""

import json, os
from datetime import datetime
from typing import Dict, List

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
        status = "✓" if self.completed else "▢"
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