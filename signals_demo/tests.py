"""
Tests that conclusively prove answers to all three signal questions
plus the Rectangle class requirements.

Run with:  python manage.py test signals_demo
"""
import threading
import time

from django.test import TestCase, TransactionTestCase
from django.db import transaction

from .models import MyModel
from .signals import RelatedModel
from .rectangle import Rectangle

# Q1 — Synchronous

class TestSignalsSynchronous(TransactionTestCase):
    """
    Proves signals are synchronous by sleeping inside the handler and
    measuring elapsed time in the caller.
    """

    def test_signal_blocks_caller(self):
        start = time.time()
        MyModel.objects.create(name="sync_test")
        elapsed = time.time() - start
        # If signals were async, elapsed would be << 2 s.
        # It is always >= 2 s because the handler sleeps synchronously.
        self.assertGreaterEqual(elapsed, 2.0,
            "Elapsed time should be >= 2 s, proving the signal is synchronous")



# Q2 — Same thread

class TestSignalsSameThread(TransactionTestCase):
    """
    Captures thread.ident inside the handler and compares it with the
    caller's thread id.  They must be identical.
    """

    def test_signal_runs_in_same_thread(self):
        captured = {}

        def capture_thread(sender, instance, **kwargs):
            captured['handler_thread'] = threading.current_thread().ident

        from django.db.models.signals import post_save
        post_save.connect(capture_thread, sender=MyModel)
        try:
            caller_thread = threading.current_thread().ident
            MyModel.objects.create(name="thread_test")
            self.assertEqual(
                caller_thread,
                captured.get('handler_thread'),
                "Handler thread id must equal caller thread id"
            )
        finally:
            post_save.disconnect(capture_thread, sender=MyModel)



# Q3 — Same database transaction

class TestSignalsSameTransaction(TransactionTestCase):
    """
    Wraps a save (and therefore the signal handler) inside an atomic block,
    then forces a rollback.  Both the primary object and the object created
    by the signal handler must disappear — proving they shared one transaction.
    """

    def test_signal_shares_transaction_with_caller(self):
        saved_pk = None

        try:
            with transaction.atomic():
                obj = MyModel.objects.create(name="tx_test")
                saved_pk = obj.pk

                # Signal handler has created a RelatedModel row by now.
                related_exists_inside = RelatedModel.objects.filter(
                    note__contains=f"pk={saved_pk}"
                ).exists()
                self.assertTrue(related_exists_inside,
                    "RelatedModel should exist before rollback")

                raise Exception("Force rollback")

        except Exception:
            pass  # expected

        # After rollback both rows must be gone.
        self.assertFalse(
            MyModel.objects.filter(pk=saved_pk).exists(),
            "MyModel row should not exist after rollback"
        )
        self.assertFalse(
            RelatedModel.objects.filter(note__contains=f"pk={saved_pk}").exists(),
            "RelatedModel row should not exist after rollback — "
            "proving it shared the caller's transaction"
        )



# Rectangle

class TestRectangle(TestCase):

    def test_initialised_with_length_and_width(self):
        rect = Rectangle(10, 5)
        self.assertEqual(rect.length, 10)
        self.assertEqual(rect.width, 5)

    def test_iterable(self):
        rect = Rectangle(7, 3)
        items = list(rect)
        self.assertEqual(len(items), 2)

    def test_iteration_order_and_format(self):
        rect = Rectangle(10, 5)
        items = list(rect)
        self.assertEqual(items[0], {'length': 10})
        self.assertEqual(items[1], {'width': 5})

    def test_integer_types(self):
        rect = Rectangle(length=4, width=2)
        length_val = list(rect)[0]['length']
        width_val  = list(rect)[1]['width']
        self.assertIsInstance(length_val, int)
        self.assertIsInstance(width_val, int)
