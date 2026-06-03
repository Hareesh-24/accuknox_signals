"""
Test suite for AccuKnox Django Trainee Assignment
===================================================
Run with:  python manage.py test signals_demo
"""

import threading
import time

from django.db import transaction
from django.test import TestCase

from .models import MyModel, RelatedModel
from .rectangle import Rectangle


# We need signals wired up — importing the module ensures @receiver decorators run.
import signals_demo.signals as _signals_module  # noqa: F401


# ---------------------------------------------------------------------------
# Q1 — Django signals are SYNCHRONOUS
# ---------------------------------------------------------------------------
class TestQ1SignalIsSynchronous(TestCase):
    """
    The q1_sync_handler sleeps for 2 seconds.
    If signals were async, create() would return almost immediately.
    The fact that it always takes >= 2 s proves the caller was blocked.
    """

    def test_caller_blocks_until_handler_finishes(self):
        start = time.time()
        MyModel.objects.create(name="q1_sync_test")
        elapsed = time.time() - start

        # The handler sleeps 2 s, so elapsed must be at least 2 s.
        self.assertGreaterEqual(
            elapsed,
            2.0,
            msg=f"Expected >= 2 s (synchronous), got {elapsed:.2f} s",
        )

    def test_handler_finished_flag_is_true_after_create(self):
        _signals_module._q1_handler_finished = False
        MyModel.objects.create(name="q1_flag_test")
        self.assertTrue(
            _signals_module._q1_handler_finished,
            "Handler must have completed before create() returned",
        )


# ---------------------------------------------------------------------------
# Q2 — Django signals run in the SAME THREAD as the caller
# ---------------------------------------------------------------------------
class TestQ2SignalRunsInSameThread(TestCase):
    """
    We capture threading.current_thread().ident inside the handler and
    compare it with the caller's ident.  They must be identical.
    """

    def test_handler_thread_matches_caller_thread(self):
        _signals_module._q2_handler_thread_id = None

        caller_thread_id = threading.current_thread().ident
        MyModel.objects.create(name="q2_thread_test")

        self.assertIsNotNone(
            _signals_module._q2_handler_thread_id,
            "Handler must have set its thread id",
        )
        self.assertEqual(
            caller_thread_id,
            _signals_module._q2_handler_thread_id,
            "Handler thread id must match the caller's thread id",
        )


# ---------------------------------------------------------------------------
# Q3 — Django signals run in the SAME DATABASE TRANSACTION as the caller
# ---------------------------------------------------------------------------
class TestQ3SignalSharesTransaction(TestCase):
    """
    The q3_transaction_handler writes a RelatedModel row.
    We wrap the whole thing in an atomic block, then roll it back.
    If handler and caller share a transaction, BOTH rows disappear.
    If they don't, the RelatedModel row would survive — but it doesn't.
    """

    def test_rollback_removes_both_rows(self):
        saved_pk = None

        try:
            with transaction.atomic():
                obj = MyModel.objects.create(name="q3_tx_test")
                saved_pk = obj.pk
                raise Exception("Intentional rollback")
        except Exception:
            pass

        self.assertFalse(
            MyModel.objects.filter(pk=saved_pk).exists(),
            "MyModel row should be gone after rollback",
        )
        self.assertFalse(
            RelatedModel.objects.filter(note__contains=f"pk={saved_pk}").exists(),
            "RelatedModel row (written by handler) should also be gone — "
            "proving it shared the same transaction",
        )

    def test_commit_keeps_both_rows(self):
        """Counter-check: when the transaction commits, both rows persist."""
        obj = MyModel.objects.create(name="q3_commit_test")

        self.assertTrue(MyModel.objects.filter(pk=obj.pk).exists())
        self.assertTrue(
            RelatedModel.objects.filter(note__contains=f"pk={obj.pk}").exists()
        )


# ---------------------------------------------------------------------------
# Rectangle class
# ---------------------------------------------------------------------------
class TestRectangle(TestCase):

    def test_iteration_order(self):
        rect = Rectangle(10, 5)
        items = list(rect)
        self.assertEqual(items[0], {"length": 10})
        self.assertEqual(items[1], {"width": 5})

    def test_iteration_length(self):
        rect = Rectangle(3, 7)
        self.assertEqual(len(list(rect)), 2)

    def test_custom_dimensions(self):
        rect = Rectangle(100, 200)
        length_item, width_item = list(rect)
        self.assertEqual(length_item["length"], 100)
        self.assertEqual(width_item["width"], 200)

    def test_is_iterable(self):
        rect = Rectangle(1, 1)
        # Should not raise
        for _ in rect:
            pass

    def test_type_hints_accepted(self):
        # Both int values should be stored as-is
        rect = Rectangle(length=8, width=4)
        self.assertEqual(rect.length, 8)
        self.assertEqual(rect.width, 4)
