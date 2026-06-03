import threading
import time

from django.db import transaction
from django.test import TestCase

import signals_demo.signals as sig
from .models import MyModel, RelatedModel
from .rectangle import Rectangle


class Q1SyncTest(TestCase):

    def test_signal_is_synchronous(self):
        sig.handler_done = False
        start = time.time()
        MyModel.objects.create(name="sync_check")
        elapsed = time.time() - start

        # handler sleeps 2 sec, so if create() returned in less than 2s
        # that would mean async - but it doesnt, it blocks
        self.assertGreaterEqual(elapsed, 2.0)
        self.assertTrue(sig.handler_done)


class Q2ThreadTest(TestCase):

    def test_same_thread(self):
        sig.signal_thread_id = None
        caller_id = threading.current_thread().ident
        MyModel.objects.create(name="thread_check")

        self.assertIsNotNone(sig.signal_thread_id)
        self.assertEqual(caller_id, sig.signal_thread_id)


class Q3TransactionTest(TestCase):

    def test_signal_shares_transaction(self):
        saved_pk = None
        try:
            with transaction.atomic():
                obj = MyModel.objects.create(name="tx_check")
                saved_pk = obj.pk
                raise Exception("force rollback")
        except:
            pass

        # both rows should be gone after rollback
        self.assertFalse(MyModel.objects.filter(pk=saved_pk).exists())
        self.assertFalse(RelatedModel.objects.filter(note__contains=f"pk {saved_pk}").exists())

    def test_rows_exist_without_rollback(self):
        obj = MyModel.objects.create(name="no_rollback")
        self.assertTrue(MyModel.objects.filter(pk=obj.pk).exists())
        self.assertTrue(RelatedModel.objects.filter(note__contains=f"pk {obj.pk}").exists())


class RectangleTest(TestCase):

    def test_iteration_gives_length_first(self):
        r = Rectangle(10, 5)
        items = list(r)
        self.assertEqual(items[0], {'length': 10})
        self.assertEqual(items[1], {'width': 5})

    def test_only_two_items(self):
        r = Rectangle(3, 7)
        self.assertEqual(len(list(r)), 2)

    def test_values_are_correct(self):
        r = Rectangle(length=20, width=8)
        self.assertEqual(r.length, 20)
        self.assertEqual(r.width, 8)
