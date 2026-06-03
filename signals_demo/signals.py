
#SIGNALS DEMO 

import threading
import time
import logging

from django.db import models, transaction
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver

from .models import MyModel

logger = logging.getLogger(__name__)



# QUESTION 1  —  Synchronous vs Asynchronous

# Proof: we sleep inside the handler and measure elapsed time in the caller.
# If signals were async, the caller would return almost immediately (<< 2 s).
# Instead the caller always waits the full 2 s → signals are SYNCHRONOUS.

@receiver(post_save, sender=MyModel)
def q1_sync_handler(sender, instance, **kwargs):
    """Sleeps 2 seconds to prove the caller is blocked (synchronous)."""
    logger.info("[Q1] Signal handler STARTED – sleeping 2 s …")
    time.sleep(2)
    logger.info("[Q1] Signal handler FINISHED after 2 s sleep")


def q1_demonstrate():
    """
    Returns elapsed seconds.  Will always be ≥ 2 s because the signal
    handler runs synchronously before this function returns.
    """
    start = time.time()
    # Saving triggers q1_sync_handler (blocks for 2 s)
    MyModel.objects.create(name="q1_test")
    elapsed = time.time() - start
    return elapsed   # expect ≥ 2.0  →  proves synchronous execution



# QUESTION 2  —  Same thread as caller?

# Proof: capture threading.current_thread().ident inside the handler and
# compare it with the caller's thread id.  They are always identical.

_q2_handler_thread_id = None   # written by handler, read by caller


@receiver(post_save, sender=MyModel)
def q2_thread_handler(sender, instance, **kwargs):
    global _q2_handler_thread_id
    _q2_handler_thread_id = threading.current_thread().ident
    logger.info(f"[Q2] Handler thread id  : {_q2_handler_thread_id}")


def q2_demonstrate():
    """
    Returns (caller_thread_id, handler_thread_id).
    Both values are always equal → signal runs in the same thread.
    """
    global _q2_handler_thread_id
    _q2_handler_thread_id = None

    caller_thread_id = threading.current_thread().ident
    logger.info(f"[Q2] Caller  thread id  : {caller_thread_id}")

    MyModel.objects.create(name="q2_test")   # triggers q2_thread_handler

    return caller_thread_id, _q2_handler_thread_id   # always equal



# QUESTION 3  —  Same database transaction as caller?

# Proof A (default – same transaction):
#   Open an atomic block, save a MyModel, let the signal handler create a
#   RelatedModel row, then ROLL BACK the whole block.
#   If both objects disappear after the rollback → they shared one transaction.
#
# Proof B (isolation via transaction.on_commit):
#   Register work inside on_commit(); that work only runs after the outer
#   transaction commits, so a rollback prevents it entirely.

class RelatedModel(models.Model):
    """Created by the signal handler to track whether it shares the transaction."""
    note = models.CharField(max_length=200)

    class Meta:
        app_label = 'signals_demo'


@receiver(post_save, sender=MyModel)
def q3_transaction_handler(sender, instance, **kwargs):
    """
    Creates a RelatedModel row inside the signal handler.
    Because no new transaction is opened here, this INSERT is part of
    whatever transaction the caller is currently in.
    """
    related = RelatedModel.objects.create(
        note=f"created by signal for MyModel pk={instance.pk}"
    )
    logger.info(
        f"[Q3] RelatedModel pk={related.pk} created INSIDE signal handler "
        f"(shares caller's transaction)"
    )


def q3_demonstrate_same_transaction():
    """
    Wraps the save (and therefore the signal handler) in an atomic block,
    then rolls back.  Both MyModel and RelatedModel rows disappear →
    they were in the SAME transaction.

    Returns (my_model_exists, related_model_exists) — both False after rollback.
    """
    my_model_pk = None
    related_before_rollback = None

    try:
        with transaction.atomic():
            obj = MyModel.objects.create(name="q3_test")
            my_model_pk = obj.pk

            # At this point the signal handler has already run and created
            # a RelatedModel row – but we're still inside the atomic block.
            related_before_rollback = RelatedModel.objects.filter(
                note__contains=f"pk={my_model_pk}"
            ).exists()
            logger.info(
                f"[Q3] Inside atomic block – "
                f"RelatedModel exists: {related_before_rollback}"   # True
            )

            raise Exception("Intentional rollback to prove shared transaction")

    except Exception as exc:
        logger.info(f"[Q3] Rolled back because: {exc}")

    my_model_exists   = MyModel.objects.filter(pk=my_model_pk).exists()
    related_exists    = RelatedModel.objects.filter(
        note__contains=f"pk={my_model_pk}"
    ).exists()

    logger.info(
        f"[Q3] After rollback → MyModel exists: {my_model_exists}, "
        f"RelatedModel exists: {related_exists}"
    )
    # Both False → signal handler ran inside the caller's transaction
    return my_model_exists, related_exists
