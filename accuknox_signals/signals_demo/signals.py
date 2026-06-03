"""
Django Signals — Proof of Behaviour
====================================

Q1: Signals are SYNCHRONOUS  (caller blocks until all handlers finish)
Q2: Signals run in the SAME THREAD as the caller
Q3: Signals run in the SAME DATABASE TRANSACTION as the caller
"""

import threading
import time

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import MyModel, RelatedModel


# ---------------------------------------------------------------------------
# Q1 — Synchronous execution
# ---------------------------------------------------------------------------
# We capture the handler's thread-id into this module-level variable so the
# test can read it after MyModel.objects.create() returns.
_q1_handler_finished = False


@receiver(post_save, sender=MyModel)
def q1_sync_handler(sender, instance, **kwargs):
    """Sleeps 2 seconds, proving the caller had to wait."""
    global _q1_handler_finished
    print("[Q1] Handler STARTED — sleeping 2 s …")
    time.sleep(2)
    _q1_handler_finished = True
    print("[Q1] Handler FINISHED")


def q1_demonstrate():
    """
    Returns the wall-clock seconds that MyModel.objects.create() took.
    If signals were async this would be ~0 s.  It's always >= 2 s, which
    proves the caller was BLOCKED — i.e. signals are synchronous.
    """
    global _q1_handler_finished
    _q1_handler_finished = False

    start = time.time()
    MyModel.objects.create(name="q1_test")
    elapsed = time.time() - start

    print(f"[Q1] create() returned after {elapsed:.2f} s  (handler_finished={_q1_handler_finished})")
    return elapsed


# ---------------------------------------------------------------------------
# Q2 — Same thread as the caller
# ---------------------------------------------------------------------------
_q2_handler_thread_id = None


@receiver(post_save, sender=MyModel)
def q2_thread_handler(sender, instance, **kwargs):
    global _q2_handler_thread_id
    _q2_handler_thread_id = threading.current_thread().ident
    print(f"[Q2] Handler running in thread {_q2_handler_thread_id}")


def q2_demonstrate():
    """
    Captures the thread-id inside the handler and compares it with the
    caller's thread-id.  They are always identical, proving same-thread
    execution.
    """
    global _q2_handler_thread_id
    _q2_handler_thread_id = None

    caller_thread_id = threading.current_thread().ident
    print(f"[Q2] Caller running in thread {caller_thread_id}")

    MyModel.objects.create(name="q2_test")

    same = (caller_thread_id == _q2_handler_thread_id)
    print(f"[Q2] Same thread? {same}  (caller={caller_thread_id}, handler={_q2_handler_thread_id})")
    return caller_thread_id, _q2_handler_thread_id


# ---------------------------------------------------------------------------
# Q3 — Same database transaction as the caller
# ---------------------------------------------------------------------------
@receiver(post_save, sender=MyModel)
def q3_transaction_handler(sender, instance, **kwargs):
    """
    Creates a RelatedModel row inside the caller's transaction.
    If we roll back that transaction, this row disappears too —
    proving both rows lived in the same transaction.
    """
    RelatedModel.objects.create(
        note=f"created by signal for MyModel pk={instance.pk}"
    )
    print(f"[Q3] Handler created RelatedModel for MyModel pk={instance.pk}")


def q3_demonstrate_same_transaction():
    """
    Wraps a MyModel.objects.create() inside an atomic block, then forces a
    rollback by raising an exception.  After the rollback we check whether
    both rows (MyModel and the RelatedModel written by the handler) are gone.

    If the handler had used its own independent transaction, the RelatedModel
    row would survive.  It doesn't — both rows vanish — conclusively proving
    they shared the same transaction.

    Returns: (my_model_exists: bool, related_model_exists: bool)
             Both will be False after the rollback.
    """
    saved_pk = None

    try:
        with transaction.atomic():
            obj = MyModel.objects.create(name="q3_test")
            saved_pk = obj.pk
            print(f"[Q3] Created MyModel pk={saved_pk} — about to roll back …")
            raise Exception("Intentional rollback to test transaction scope")
    except Exception:
        pass  # swallow the intentional exception

    my_exists = MyModel.objects.filter(pk=saved_pk).exists()
    related_exists = RelatedModel.objects.filter(
        note__contains=f"pk={saved_pk}"
    ).exists()

    print(f"[Q3] After rollback — MyModel exists? {my_exists} | RelatedModel exists? {related_exists}")
    return my_exists, related_exists
