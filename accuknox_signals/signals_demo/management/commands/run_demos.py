from django.core.management.base import BaseCommand
from signals_demo.signals import check_sync, check_thread, check_transaction
from signals_demo.rectangle import Rectangle


class Command(BaseCommand):
    help = 'runs demos for all 3 signal questions and rectangle'

    def handle(self, *args, **options):

        print("\n--- Q1: sync or async? ---")
        elapsed = check_sync()
        if elapsed >= 2.0:
            print(f"signal is SYNCHRONOUS (blocked for {elapsed:.2f}s)")
        
        print("\n--- Q2: same thread? ---")
        caller, handler = check_thread()
        print(f"caller={caller}, handler={handler}, same={caller == handler}")

        print("\n--- Q3: same transaction? ---")
        my_row, related_row = check_transaction()
        print(f"after rollback: my_row={my_row}, related_row={related_row}")
        print("both False means they were in same transaction")

        print("\n--- Rectangle ---")
        r = Rectangle(10, 5)
        for item in r:
            print(item)
