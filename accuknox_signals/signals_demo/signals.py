import time
import threading

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import MyModel, RelatedModel


# ---- Q1 - checking if signals are sync or async ----

handler_done = False

@receiver(post_save, sender=MyModel)
def slow_handler(sender, instance, **kwargs):
    global handler_done
    print("signal handler started, sleeping 2 sec...")
    time.sleep(2)
    handler_done = True
    print("signal handler done")


def check_sync():
    global handler_done
    handler_done = False

    t1 = time.time()
    MyModel.objects.create(name="test_sync")
    t2 = time.time()

    elapsed = t2 - t1
    print(f"create() took {elapsed:.2f}s, handler_done={handler_done}")
    # if it was async, elapsed would be like 0.001s
    # but its always >= 2s which means caller was waiting = synchronous
    return elapsed


# ---- Q2 - checking if signal runs in same thread ----

signal_thread_id = None

@receiver(post_save, sender=MyModel)
def thread_check_handler(sender, instance, **kwargs):
    global signal_thread_id
    signal_thread_id = threading.current_thread().ident
    print(f"inside handler, thread id = {signal_thread_id}")


def check_thread():
    global signal_thread_id
    signal_thread_id = None

    my_thread = threading.current_thread().ident
    print(f"caller thread id = {my_thread}")

    MyModel.objects.create(name="test_thread")

    print(f"same thread? {my_thread == signal_thread_id}")
    return my_thread, signal_thread_id


# ---- Q3 - checking if signal shares the db transaction ----

@receiver(post_save, sender=MyModel)
def transaction_handler(sender, instance, **kwargs):
    # creating a related row inside same transaction (no new atomic block)
    RelatedModel.objects.create(note=f"signal row for pk {instance.pk}")
    print(f"created RelatedModel inside signal for pk={instance.pk}")


def check_transaction():
    saved_pk = None

    try:
        with transaction.atomic():
            obj = MyModel.objects.create(name="test_tx")
            saved_pk = obj.pk
            # signal already ran above, RelatedModel row should exist now
            # now lets rollback everything
            raise Exception("rollback on purpose")
    except:
        pass

    # if signal ran in same transaction, both rows should be gone
    my_row = MyModel.objects.filter(pk=saved_pk).exists()
    related_row = RelatedModel.objects.filter(note__contains=f"pk {saved_pk}").exists()

    print(f"after rollback - MyModel exists: {my_row}, RelatedModel exists: {related_row}")
    # both are False -> they were in same transaction
    return my_row, related_row
