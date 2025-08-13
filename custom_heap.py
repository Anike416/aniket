from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Generic, Hashable, Iterable, Iterator, List, Optional, Tuple, TypeVar
import heapq

T = TypeVar("T")


class _HeapItem(Generic[T]):
    """
    Internal wrapper that provides custom comparison using either a key function
    or a comparator, with optional reverse order and stability via a tie-breaker.
    """

    __slots__ = ("value", "_key_func", "_cmp_func", "_reverse", "_stable", "_tie_breaker", "_key_value")

    def __init__(
        self,
        value: T,
        key_func: Optional[Callable[[T], Any]],
        cmp_func: Optional[Callable[[T, T], int]],
        reverse: bool,
        stable: bool,
        tie_breaker: int,
    ) -> None:
        self.value = value
        self._key_func = key_func
        self._cmp_func = cmp_func
        self._reverse = reverse
        self._stable = stable
        self._tie_breaker = tie_breaker
        self._key_value = key_func(value) if key_func is not None else None

    def __lt__(self, other: "_HeapItem[T]") -> bool:  # type: ignore[override]
        # Comparator path has precedence if provided
        if self._cmp_func is not None:
            cmp_result = self._cmp_func(self.value, other.value)
            if cmp_result == 0:
                # Stable: fall back to tie breaker
                return self._tie_breaker < other._tie_breaker if self._stable else False
            # reverse means invert comparison
            return cmp_result > 0 if self._reverse else cmp_result < 0

        # Key path
        left_key = self._key_value if self._key_func is not None else self.value
        right_key = other._key_value if other._key_func is not None else other.value

        if left_key == right_key:
            return self._tie_breaker < other._tie_breaker if self._stable else False

        if self._reverse:
            return left_key > right_key
        return left_key < right_key


class CustomHeap(Generic[T]):
    """
    A customizable binary heap built on top of heapq supporting:
    - custom key function or comparator (cmp)
    - min-heap (default) or max-heap (reverse=True)
    - stability (insertion order preserved among equal keys)

    Note: If both key and cmp are provided, ValueError is raised.
    """

    def __init__(
        self,
        iterable: Optional[Iterable[T]] = None,
        *,
        key: Optional[Callable[[T], Any]] = None,
        cmp: Optional[Callable[[T, T], int]] = None,
        reverse: bool = False,
        stable: bool = True,
    ) -> None:
        if key is not None and cmp is not None:
            raise ValueError("Provide either key or cmp, not both.")
        self._key = key
        self._cmp = cmp
        self._reverse = reverse
        self._stable = stable
        self._heap: List[_HeapItem[T]] = []
        self._counter = 0

        if iterable is not None:
            for item in iterable:
                self.push(item)

    def __len__(self) -> int:
        return len(self._heap)

    def __bool__(self) -> bool:
        return bool(self._heap)

    def push(self, item: T) -> None:
        self._counter += 1
        wrapped = _HeapItem(
            value=item,
            key_func=self._key,
            cmp_func=self._cmp,
            reverse=self._reverse,
            stable=self._stable,
            tie_breaker=self._counter,
        )
        heapq.heappush(self._heap, wrapped)

    def pop(self) -> T:
        if not self._heap:
            raise IndexError("pop from empty heap")
        wrapped = heapq.heappop(self._heap)
        return wrapped.value

    def peek(self) -> T:
        if not self._heap:
            raise IndexError("peek from empty heap")
        return self._heap[0].value

    def to_sorted_list(self) -> List[T]:
        # Non-destructive: copy and drain
        copy = list(self._heap)
        heapq.heapify(copy)
        result: List[T] = []
        while copy:
            result.append(heapq.heappop(copy).value)
        return result


class DaryHeap(Generic[T]):
    """
    A d-ary heap implementation (d >= 2) with customizable ordering via key or cmp.

    For d=2 it behaves like a binary heap, but higher d can reduce tree height
    while increasing per-sift costs.
    """

    def __init__(
        self,
        d: int = 2,
        iterable: Optional[Iterable[T]] = None,
        *,
        key: Optional[Callable[[T], Any]] = None,
        cmp: Optional[Callable[[T, T], int]] = None,
        reverse: bool = False,
        stable: bool = True,
    ) -> None:
        if d < 2:
            raise ValueError("d must be >= 2")
        if key is not None and cmp is not None:
            raise ValueError("Provide either key or cmp, not both.")
        self._d = d
        self._key = key
        self._cmp = cmp
        self._reverse = reverse
        self._stable = stable
        self._counter = 0
        self._data: List[_HeapItem[T]] = []

        if iterable is not None:
            for item in iterable:
                self.push(item)

    def __len__(self) -> int:
        return len(self._data)

    def __bool__(self) -> bool:
        return bool(self._data)

    def _compare(self, a: _HeapItem[T], b: _HeapItem[T]) -> bool:
        # Return True if a should come before b
        return a < b

    def _parent_index(self, i: int) -> int:
        return (i - 1) // self._d

    def _child_index(self, i: int, k: int) -> int:
        # k in [0, d-1]
        return self._d * i + k + 1

    def push(self, item: T) -> None:
        self._counter += 1
        wrapped = _HeapItem(
            value=item,
            key_func=self._key,
            cmp_func=self._cmp,
            reverse=self._reverse,
            stable=self._stable,
            tie_breaker=self._counter,
        )
        self._data.append(wrapped)
        self._sift_up(len(self._data) - 1)

    def pop(self) -> T:
        if not self._data:
            raise IndexError("pop from empty heap")
        last_index = len(self._data) - 1
        self._swap(0, last_index)
        min_item = self._data.pop()
        if self._data:
            self._sift_down(0)
        return min_item.value

    def peek(self) -> T:
        if not self._data:
            raise IndexError("peek from empty heap")
        return self._data[0].value

    def _swap(self, i: int, j: int) -> None:
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def _sift_up(self, idx: int) -> None:
        i = idx
        while i > 0:
            p = self._parent_index(i)
            if self._compare(self._data[i], self._data[p]):
                self._swap(i, p)
                i = p
            else:
                break

    def _sift_down(self, idx: int) -> None:
        i = idx
        size = len(self._data)
        while True:
            best = i
            first_child = self._child_index(i, 0)
            if first_child >= size:
                break
            # Check up to d children
            for k in range(self._d):
                child = first_child + k
                if child < size and self._compare(self._data[child], self._data[best]):
                    best = child
            if best == i:
                break
            self._swap(i, best)
            i = best


@dataclass(order=False)
class _PQEntry(Generic[T]):
    # This entry is comparable via custom __lt__ implemented below
    priority_value: Any
    tie_breaker: int
    item_id: Hashable
    payload: Optional[T]
    removed: bool = False
    reverse: bool = False

    def __lt__(self, other: "_PQEntry[T]") -> bool:  # type: ignore[override]
        if self.priority_value == other.priority_value:
            return self.tie_breaker < other.tie_breaker
        return (
            self.priority_value > other.priority_value
            if self.reverse
            else self.priority_value < other.priority_value
        )


class MutablePriorityQueue(Generic[T]):
    """
    A priority queue that supports efficient update/remove by item_id.

    - push(item_id, priority, payload=None)
    - update(item_id, new_priority)
    - remove(item_id)
    - pop() -> tuple[item_id, priority, payload]
    - peek() -> tuple[item_id, priority, payload]

    Note: lower priority_value means higher priority by default (min-heap semantics).
    Set reverse=True for max-heap semantics.
    """

    def __init__(self, *, reverse: bool = False) -> None:
        self._heap: List[_PQEntry[T]] = []
        self._finder: dict[Hashable, _PQEntry[T]] = {}
        self._counter = 0
        self._reverse = reverse

    def __len__(self) -> int:
        return len(self._finder)

    def __bool__(self) -> bool:
        return bool(self._finder)

    def push(self, item_id: Hashable, priority: Any, payload: Optional[T] = None) -> None:
        if item_id in self._finder:
            # Treat as update
            self.update(item_id, priority, payload)
            return
        self._counter += 1
        entry = _PQEntry(priority, self._counter, item_id, payload, removed=False, reverse=self._reverse)
        self._finder[item_id] = entry
        heapq.heappush(self._heap, entry)

    def update(self, item_id: Hashable, new_priority: Any, payload: Optional[T] = None) -> None:
        if item_id not in self._finder:
            # Insert as new
            self.push(item_id, new_priority, payload)
            return
        # Mark old as removed and insert a new one
        old_entry = self._finder[item_id]
        old_entry.removed = True
        self._counter += 1
        new_entry = _PQEntry(new_priority, self._counter, item_id, payload if payload is not None else old_entry.payload, removed=False, reverse=self._reverse)
        self._finder[item_id] = new_entry
        heapq.heappush(self._heap, new_entry)

    def remove(self, item_id: Hashable) -> None:
        if item_id in self._finder:
            entry = self._finder.pop(item_id)
            entry.removed = True

    def _discard_removed(self) -> None:
        while self._heap and self._heap[0].removed:
            heapq.heappop(self._heap)

    def peek(self) -> Tuple[Hashable, Any, Optional[T]]:
        self._discard_removed()
        if not self._heap:
            raise IndexError("peek from empty priority queue")
        top = self._heap[0]
        return top.item_id, top.priority_value, top.payload

    def pop(self) -> Tuple[Hashable, Any, Optional[T]]:
        while self._heap:
            entry = heapq.heappop(self._heap)
            if not entry.removed:
                # Remove from finder and return
                self._finder.pop(entry.item_id, None)
                return entry.item_id, entry.priority_value, entry.payload
        raise IndexError("pop from empty priority queue")

    def contains(self, item_id: Hashable) -> bool:
        return item_id in self._finder


__all__ = [
    "CustomHeap",
    "DaryHeap",
    "MutablePriorityQueue",
]