from dataclasses import dataclass


@dataclass
class Todo:
    id: int
    title: str
    done: bool = False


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

    def delete(self, todo_id):
        self._get(todo_id)
        del self._items[todo_id]

    def _get(self, todo_id):
        if todo_id not in self._items:
            raise KeyError(todo_id)
        return self._items[todo_id]
