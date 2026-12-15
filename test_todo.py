import unittest

from todo import TodoList


class TodoListTest(unittest.TestCase):
    def test_add_assigns_incrementing_ids(self):
        t = TodoList()
        self.assertEqual(t.add("a").id, 1)
        self.assertEqual(t.add("b").id, 2)
        self.assertEqual([x.title for x in t.list()], ["a", "b"])
        self.assertFalse(t.list()[0].done)

    def test_add_empty_title_raises(self):
        for title in ["", "   ", None]:
            with self.assertRaises(ValueError):
                TodoList().add(title)

    def test_complete(self):
        t = TodoList()
        t.add("a")
        t.complete(1)
        self.assertTrue(t.list()[0].done)

    def test_delete_keeps_ids_increasing(self):
        t = TodoList()
        t.add("a")
        t.delete(1)
        self.assertEqual(t.list(), [])
        self.assertEqual(t.add("b").id, 2)

    def test_missing_id_raises(self):
        t = TodoList()
        with self.assertRaises(KeyError):
            t.complete(1)
        with self.assertRaises(KeyError):
            t.delete(1)

    def test_reply_to_comment(self):
        t = TodoList()
        t.add("a")
        c = t.add_comment(1, "hi")
        r = t.add_comment(1, "re", parent_id=c.id)
        self.assertEqual(r.parent_id, c.id)
        self.assertEqual(t.replies(c.id), [r])
        self.assertEqual(len(t.comments(1)), 2)

    def test_comment_validation(self):
        t = TodoList()
        t.add("a")
        t.add("b")
        c = t.add_comment(1, "hi")
        with self.assertRaises(ValueError):
            t.add_comment(1, " ")
        with self.assertRaises(KeyError):
            t.add_comment(1, "x", parent_id=99)
        with self.assertRaises(KeyError):
            t.add_comment(2, "x", parent_id=c.id)
        with self.assertRaises(KeyError):
            t.add_comment(9, "x")

    def test_delete_removes_comments(self):
        t = TodoList()
        t.add("a")
        t.add_comment(1, "hi")
        t.delete(1)
        self.assertEqual(t.comments(1), [])


if __name__ == "__main__":
    unittest.main()
