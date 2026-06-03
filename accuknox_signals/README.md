# AccuKnox Django Assignment

**Hareesh Saravanan** | hareeshsaravanan5@gmail.com

## Setup

```
pip install django
python manage.py migrate
```

## Run tests

```
python manage.py test signals_demo
```

## Run demo

```
python manage.py run_demos
```

---

## Q1 - Are django signals sync or async?

**Answer: Synchronous**

The signal handler runs before the caller gets back control. To prove this i added a `time.sleep(2)` inside the handler and timed how long `MyModel.objects.create()` takes on the caller side. It always blocks for 2+ seconds which means the caller was waiting for the handler to finish - that's synchronous behavior.

If it was async, create() would return instantly and the elapsed time would be near 0.

---

## Q2 - Do signals run in same thread as caller?

**Answer: Yes**

I captured `threading.current_thread().ident` both in the caller and inside the signal handler. They are always the same value which proves the handler runs in the same thread.

---

## Q3 - Do signals run in same db transaction as caller?

**Answer: Yes (by default)**

The signal handler creates a RelatedModel row when MyModel is saved. I wrapped the create() call in a `transaction.atomic()` block and then raised an exception to force a rollback.

After rollback both rows are gone - the MyModel row and the RelatedModel row that the signal created. If they were in separate transactions, the RelatedModel row would still be there after the rollback. Since both disappear it proves they shared the same transaction.

---

## Rectangle class

```python
class Rectangle:
    def __init__(self, length: int, width: int):
        self.length = length
        self.width = width

    def __iter__(self):
        yield {'length': self.length}
        yield {'width': self.width}
```

used `yield` inside `__iter__` to make it iterable without needing a separate iterator class. yields length first then width as required.

```python
r = Rectangle(10, 5)
for item in r:
    print(item)

# {'length': 10}
# {'width': 5}
```
