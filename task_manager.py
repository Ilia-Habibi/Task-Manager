"""
Task Manager CLI
A simple command-line task manager with local JSON storage
"""

from datetime import datetime
from typing import Dict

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
