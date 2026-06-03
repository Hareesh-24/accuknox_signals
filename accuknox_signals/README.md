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
    ├── apps.py              ← registers signal handlers via ready()
    ├── models.py            ← MyModel, RelatedModel
    ├── signals.py           ← all three signal proofs + demo functions
    ├── rectangle.py         ← Rectangle class
    ├── tests.py             ← full test suite
    └── management/
        └── commands/
            └── run_demos.py ← interactive CLI demo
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

## Q1 — Are Django signals synchronous or asynchronous?

**Answer: SYNCHRONOUS.**

When a signal is fired, every connected receiver runs to completion *before*
`send()` (and therefore the caller) returns.  The caller is fully blocked for
the duration of all handlers.

### Proof — `signals_demo/signals.py` → `q1_demonstrate()`

The `q1_sync_handler` sleeps for **2 seconds** when a `MyModel` instance is
saved.  We time the `MyModel.objects.create()` call on the caller side.

- If signals were **async**, `create()` would return in ~0 ms.
- Because signals are **sync**, `create()` always takes **≥ 2 s** — the caller
  was blocked the entire time the handler ran.

---

## Q2 — Do Django signals run in the same thread as the caller?

**Answer: YES.**

The handler always executes on the exact same OS thread that fired the signal.

### Proof — `signals_demo/signals.py` → `q2_demonstrate()`

`threading.current_thread().ident` gives the unique numeric id of the running
thread.  We capture it both in the caller and inside `q2_thread_handler`.
They are always equal — same thread, no dispatching to a worker pool.

---

## Q3 — Do Django signals run in the same database transaction as the caller?

**Answer: YES (by default).**

Signal handlers are called within whatever database transaction is active at
the point the signal fires.  No implicit transaction boundary is introduced.

### Proof — `signals_demo/signals.py` → `q3_demonstrate_same_transaction()`

`q3_transaction_handler` writes a `RelatedModel` row when `MyModel` is saved.
We wrap `MyModel.objects.create()` in an `atomic()` block, then force a
rollback by raising an exception.

After the rollback:
- The `MyModel` row is **gone** ✓
- The `RelatedModel` row (written by the handler) is also **gone** ✓

If the handler had used its own independent transaction, the `RelatedModel`
row would survive the rollback.  It doesn't — both rows share the same fate —
conclusively proving they ran in the same transaction.

---

## Rectangle Class

**File:** `signals_demo/rectangle.py`

```python
class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}
```

### Usage

```python
rect = Rectangle(10, 5)
for item in rect:
    print(item)

# Output:
# {'length': 10}
# {'width': 5}
```

`__iter__` is implemented as a generator using `yield` — the cleanest approach
without a separate iterator class.  Length is always yielded first, width
second, matching the spec exactly.
