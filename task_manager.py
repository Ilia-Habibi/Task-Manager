"""
Task Manager CLI
A simple command-line task manager with local JSON storage
"""

from datetime import datetime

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

        