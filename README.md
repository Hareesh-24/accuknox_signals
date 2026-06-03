# AccuKnox Django Trainee Assignment
**Hareesh Saravanan** | hareeshsaravanan5@gmail.com

---

## Project Structure

```
accuknox_signals/
├── manage.py
├── README.md
├── accuknox_signals/
│   └── settings.py
└── signals_demo/
    ├── apps.py            ← registers signal handlers via ready()
    ├── models.py          ← MyModel, RelatedModel
    ├── signals.py         ← all three signal proofs + demo functions
    ├── rectangle.py       ← Rectangle class
    ├── tests.py           ← test suite (all questions)
    └── management/
        └── commands/
            └── run_demos.py
```

## Setup

```bash
pip install django
python manage.py migrate
```

## Run Tests

```bash
python manage.py test signals_demo
```

## Run Interactive Demo

```bash
python manage.py run_demos
```

---

## Question 1 — Are Django signals synchronous or asynchronous?

**Answer: SYNCHRONOUS.**

Django signals are executed synchronously. When a signal is sent, every connected
receiver runs **before** control returns to the caller. The caller is blocked until
all handlers complete.

### Proof (signals_demo/signals.py → q1_demonstrate)

```python
import time
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import MyModel

@receiver(post_save, sender=MyModel)
def q1_sync_handler(sender, instance, **kwargs):
    print("Handler STARTED – sleeping 2 s …")
    time.sleep(2)                     # <── blocks for 2 seconds
    print("Handler FINISHED")

def q1_demonstrate():
    start = time.time()
    MyModel.objects.create(name="q1_test")   # triggers handler above
    elapsed = time.time() - start
    return elapsed      # always >= 2.0 s → caller was BLOCKED = SYNCHRONOUS
```

**Why this proves synchronous execution:**  
If signals were asynchronous, `MyModel.objects.create()` would return almost
instantly (<<2 s). Instead, it always returns after ≥2 s — the caller waited
for the handler to finish, proving synchronous execution.

---

## Question 2 — Do Django signals run in the same thread as the caller?

**Answer: YES.**

The signal handler always executes in the exact same OS thread as the code
that triggered the signal.

### Proof (signals_demo/signals.py → q2_demonstrate)

```python
import threading
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import MyModel

_q2_handler_thread_id = None

@receiver(post_save, sender=MyModel)
def q2_thread_handler(sender, instance, **kwargs):
    global _q2_handler_thread_id
    _q2_handler_thread_id = threading.current_thread().ident

def q2_demonstrate():
    caller_thread_id = threading.current_thread().ident
    MyModel.objects.create(name="q2_test")    # triggers handler
    return caller_thread_id, _q2_handler_thread_id   # always equal
```

**Why this proves same-thread execution:**  
`threading.current_thread().ident` returns the unique numeric id of the
currently running thread. Capturing it inside the handler and comparing it
with the caller's id always yields identical values.

---

## Question 3 — Do Django signals run in the same database transaction as the caller?

**Answer: YES (by default).**

By default, signal handlers are called within whatever database transaction
is active at the point the signal fires. There is no implicit transaction
boundary between the caller and the handler.

### Proof (signals_demo/signals.py → q3_demonstrate_same_transaction)

```python
from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import MyModel
from .signals import RelatedModel

@receiver(post_save, sender=MyModel)
def q3_transaction_handler(sender, instance, **kwargs):
    # Creates a row INSIDE the caller's transaction (no new atomic block opened)
    RelatedModel.objects.create(note=f"created by signal for MyModel pk={instance.pk}")

def q3_demonstrate_same_transaction():
    saved_pk = None
    try:
        with transaction.atomic():
            obj = MyModel.objects.create(name="q3_test")
            saved_pk = obj.pk
            # Signal handler has already run → RelatedModel row exists IN this transaction
            raise Exception("Intentional rollback")   # <── rolls back EVERYTHING
    except Exception:
        pass

    # After rollback: both rows are gone → they shared the same transaction
    my_exists      = MyModel.objects.filter(pk=saved_pk).exists()       # False
    related_exists = RelatedModel.objects.filter(
        note__contains=f"pk={saved_pk}"
    ).exists()                                                           # False
    return my_exists, related_exists
```

**Why this proves same-transaction execution:**  
The signal handler creates a `RelatedModel` row. When we roll back the
surrounding `atomic()` block, **both** the `MyModel` row and the
`RelatedModel` row disappear. If the handler had run in its own independent
transaction, the `RelatedModel` row would survive the rollback. Its
disappearance conclusively proves the handler shared the caller's transaction.

---

## Rectangle Class

```python
# signals_demo/rectangle.py

class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}


# Usage
rect = Rectangle(10, 5)
for item in rect:
    print(item)

# Output:
# {'length': 10}
# {'width': 5}
```

**Design decisions:**
- `__iter__` is implemented as a generator using `yield` — the cleanest way to
  make a class iterable without a separate iterator class.
- Yields `{'length': …}` first, then `{'width': …}`, exactly as specified.
- Type hints on `__init__` (`length: int`, `width: int`) satisfy requirement 1.
