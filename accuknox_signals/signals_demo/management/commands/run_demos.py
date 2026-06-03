"""
Interactive demo command
Run with:  python manage.py run_demos
"""

from django.core.management.base import BaseCommand

from signals_demo.signals import (
    q1_demonstrate,
    q2_demonstrate,
    q3_demonstrate_same_transaction,
)
from signals_demo.rectangle import Rectangle


class Command(BaseCommand):
    help = "Run interactive demos for all three Django Signal questions + Rectangle"

    def handle(self, *args, **options):
        sep = "=" * 60

        # -- Q1 ----------------------------------------------------------------
        self.stdout.write(f"\n{sep}")
        self.stdout.write("Q1 — Are Django signals synchronous or asynchronous?")
        self.stdout.write(sep)
        elapsed = q1_demonstrate()
        if elapsed >= 2.0:
            self.stdout.write(
                self.style.SUCCESS(
                    f"RESULT: create() blocked for {elapsed:.2f} s  → SYNCHRONOUS ✓"
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR(
                    f"RESULT: create() returned in {elapsed:.2f} s  → unexpected!"
                )
            )

        # -- Q2 ----------------------------------------------------------------
        self.stdout.write(f"\n{sep}")
        self.stdout.write("Q2 — Do signals run in the same thread as the caller?")
        self.stdout.write(sep)
        caller_tid, handler_tid = q2_demonstrate()
        if caller_tid == handler_tid:
            self.stdout.write(
                self.style.SUCCESS(
                    f"RESULT: caller thread={caller_tid}, handler thread={handler_tid}  → SAME THREAD ✓"
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR(
                    f"RESULT: caller={caller_tid}, handler={handler_tid}  → DIFFERENT threads!"
                )
            )

        # -- Q3 ----------------------------------------------------------------
        self.stdout.write(f"\n{sep}")
        self.stdout.write("Q3 — Do signals run in the same DB transaction as the caller?")
        self.stdout.write(sep)
        my_exists, related_exists = q3_demonstrate_same_transaction()
        if not my_exists and not related_exists:
            self.stdout.write(
                self.style.SUCCESS(
                    "RESULT: Both rows vanished after rollback → handler shared the SAME TRANSACTION ✓"
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR(
                    f"RESULT: my_exists={my_exists}, related_exists={related_exists}  → unexpected!"
                )
            )

        # -- Rectangle ---------------------------------------------------------
        self.stdout.write(f"\n{sep}")
        self.stdout.write("Rectangle class demo")
        self.stdout.write(sep)
        rect = Rectangle(10, 5)
        self.stdout.write("rect = Rectangle(10, 5)")
        self.stdout.write("Iterating over rect:")
        for item in rect:
            self.stdout.write(f"  {item}")

        self.stdout.write(f"\n{sep}\n")
