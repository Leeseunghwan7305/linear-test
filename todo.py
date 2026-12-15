from dataclasses import dataclass, field


@dataclass
class Todo:
    id: int
    title: str
    done: bool = False
    comments: list = field(default_factory=list)


class TodoList:
    def __init__(self):
        self._items = {}
        self._next_id = 1

    def add(self, title):
        if not title or not title.strip():
            raise ValueError("title must not be empty")
        todo = Todo(self._next_id, title)
        self._items[todo.id] = todo
        self._next_id += 1
        return todo

    def list(self):
        return list(self._items.values())

    def complete(self, todo_id):
        self._get(todo_id).done = True

    def add_comment(self, todo_id, text):
        if not text or not text.strip():
            raise ValueError("comment must not be empty")
        todo = self._get(todo_id)
        todo.comments.append(text)
        return todo

    def delete(self, todo_id):
        self._get(todo_id)
        del self._items[todo_id]

    def _get(self, todo_id):
        if todo_id not in self._items:
            raise KeyError(todo_id)
        return self._items[todo_id]
