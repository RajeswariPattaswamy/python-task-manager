from dataclasses import dataclass


PRIORITIES = ("low", "normal", "high")


@dataclass
class Task:
    task_id: int
    title: str
    completed: bool = False
    priority: str = "normal"

    def __post_init__(self):
        if isinstance(self.task_id, bool) or not isinstance(self.task_id, int):
            raise ValueError("Task ID must be a whole number.")
        if not isinstance(self.title, str) or not self.title.strip():
            raise ValueError("Task description cannot be empty.")
        self.title = self.title.strip()
        if not isinstance(self.completed, bool):
            raise ValueError("Task completion status must be true or false.")
        if self.priority not in PRIORITIES:
            raise ValueError(
                f"Task priority must be one of: {', '.join(PRIORITIES)}."
            )

    def to_dict(self):
        return {
            "id": self.task_id,
            "title": self.title,
            "completed": self.completed,
            "priority": self.priority,
        }

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Each task in the tasks file must be an object.")
        try:
            return cls(
                task_id=data["id"],
                title=data["title"],
                completed=data["completed"],
                priority=data.get("priority", "normal"),
            )
        except KeyError as error:
            raise ValueError(f"Task is missing required field: {error.args[0]}") from error
