"""
Management command: python manage.py run_demos

Runs all three signal proofs and the Rectangle demo, printing clear output.
"""
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Run all AccuKnox assignment demos"

    def handle(self, *args, **options):
        self.stdout.write("\n" + "=" * 60)
        self.stdout.write("  AccuKnox Django Trainee Assignment – Demo Runner")
        self.stdout.write("=" * 60)

        # ── Q1 ────────────────────────────────────────────────────────────
        self.stdout.write("\n[Q1] Django signals are SYNCHRONOUS")
        self.stdout.write("-" * 40)
        from signals_demo.signals import q1_demonstrate
        elapsed = q1_demonstrate()
        self.stdout.write(
            f"  Caller waited {elapsed:.2f}s (>=2.0s expected)\n"
            f"  Proves signals block the caller = SYNCHRONOUS"
        )

        # ── Q2 ────────────────────────────────────────────────────────────
        self.stdout.write("\n[Q2] Signals run in the SAME THREAD as the caller")
        self.stdout.write("-" * 40)
        from signals_demo.signals import q2_demonstrate
        caller_id, handler_id = q2_demonstrate()
        match = caller_id == handler_id
        self.stdout.write(
            f"  Caller  thread id : {caller_id}\n"
            f"  Handler thread id : {handler_id}\n"
            f"  Same thread?      : {match}"
        )

        # ── Q3 ────────────────────────────────────────────────────────────
        self.stdout.write("\n[Q3] Signals run in the SAME DB TRANSACTION as the caller")
        self.stdout.write("-" * 40)
        from signals_demo.signals import q3_demonstrate_same_transaction
        my_exists, related_exists = q3_demonstrate_same_transaction()
        self.stdout.write(
            f"  MyModel exists after rollback     : {my_exists}\n"
            f"  RelatedModel exists after rollback: {related_exists}\n"
            f"  Both False = shared transaction"
        )

        # ── Rectangle ─────────────────────────────────────────────────────
        self.stdout.write("\n[Rectangle] Custom iterable class")
        self.stdout.write("-" * 40)
        from signals_demo.rectangle import Rectangle
        rect = Rectangle(10, 5)
        for item in rect:
            self.stdout.write(f"  {item}")

        self.stdout.write("\n" + "=" * 60 + "\n")
