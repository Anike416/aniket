class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next
    
    def __lt__(self, other):
        return self.val < other.val
    
    def __repr__(self):
        return f"ListNode({self.val})"

class Customheap:
    def __init__(self):
        self.heap = []
    
    def push(self, item):
        """Add an item to the heap"""
        self.heap.append(item)
        self._heapify_up(len(self.heap) - 1)
    
    def pop(self):
        """Remove and return the smallest item from the heap"""
        if not self.heap:
            raise IndexError("pop from empty heap")
        
        if len(self.heap) == 1:
            return self.heap.pop()
        
        # Replace root with last element and heapify down
        root = self.heap[0]
        self.heap[0] = self.heap.pop()
        self._heapify_down(0)
        return root
    
    def peek(self):
        """Return the smallest item without removing it"""
        if not self.heap:
            raise IndexError("peek from empty heap")
        return self.heap[0]
    
    def is_empty(self):
        """Check if heap is empty"""
        return len(self.heap) == 0
    
    def size(self):
        """Return the number of items in the heap"""
        return len(self.heap)
    
    def _heapify_up(self, index):
        """Move element up to maintain heap property"""
        parent_index = (index - 1) // 2
        
        if index > 0 and self.heap[index] < self.heap[parent_index]:
            self.heap[index], self.heap[parent_index] = self.heap[parent_index], self.heap[index]
            self._heapify_up(parent_index)
    
    def _heapify_down(self, index):
        """Move element down to maintain heap property"""
        smallest = index
        left_child = 2 * index + 1
        right_child = 2 * index + 2
        
        if (left_child < len(self.heap) and 
            self.heap[left_child] < self.heap[smallest]):
            smallest = left_child
        
        if (right_child < len(self.heap) and 
            self.heap[right_child] < self.heap[smallest]):
            smallest = right_child
        
        if smallest != index:
            self.heap[index], self.heap[smallest] = self.heap[smallest], self.heap[index]
            self._heapify_down(smallest)