from dataclasses import dataclass


@dataclass
class Todo:
    id: int
    title: str
    done: bool = False


@dataclass
class Comment:
    id: int
    todo_id: int
    text: str
    parent_id: int = None


class TodoList:
    def __init__(self):
        self._items = {}
        self._next_id = 1
        self._comments = {}
        self._next_comment_id = 1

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
        self._comments = {
            k: c for k, c in self._comments.items() if c.todo_id != todo_id
        }

    def add_comment(self, todo_id, text, parent_id=None):
        """투두에 댓글을 달거나, parent_id가 있으면 해당 댓글에 대댓글을 단다."""
        self._get(todo_id)
        if not text or not text.strip():
            raise ValueError("text must not be empty")
        if parent_id is not None:
            parent = self._comments.get(parent_id)
            if parent is None or parent.todo_id != todo_id:
                raise KeyError(parent_id)
        comment = Comment(self._next_comment_id, todo_id, text, parent_id)
        self._comments[comment.id] = comment
        self._next_comment_id += 1
        return comment

    def comments(self, todo_id):
        return [c for c in self._comments.values() if c.todo_id == todo_id]

    def replies(self, comment_id):
        return [c for c in self._comments.values() if c.parent_id == comment_id]

    def _get(self, todo_id):
        if todo_id not in self._items:
            raise KeyError(todo_id)
        return self._items[todo_id]
