from customheap import Customheap, ListNode
import heapq

class Solution:
    
    def mergeKLists(self, arr):
        """
        Merge k sorted linked lists using custom heap
        Args:
            arr: List of ListNode heads (k sorted linked lists)
        Returns:
            Head of the merged sorted linked list
        """
        if not arr or len(arr) == 0:
            return None
        
        # Create custom heap
        heap = Customheap()
        
        # Add the head of each non-empty list to the heap
        for head in arr:
            if head:
                heap.push(head)
        
        # Create dummy head for result
        dummy = ListNode(0)
        current = dummy
        
        # Extract minimum node and add next node from same list
        while not heap.is_empty():
            # Get the node with minimum value
            min_node = heap.pop()
            
            # Add it to result
            current.next = min_node
            current = current.next
            
            # If there's a next node in the same list, add it to heap
            if min_node.next:
                heap.push(min_node.next)
        
        return dummy.next
    
    def mergeKListsHeapq(self, arr):
        """
        Alternative implementation using Python's heapq
        """
        if not arr or len(arr) == 0:
            return None
        
        # Create heap with (value, unique_id, node) tuples
        heap = []
        
        # Add the head of each non-empty list to the heap
        for i, head in enumerate(arr):
            if head:
                heapq.heappush(heap, (head.val, i, head))
        
        # Create dummy head for result
        dummy = ListNode(0)
        current = dummy
        next_id = len(arr)  # For unique IDs when adding new nodes
        
        # Extract minimum node and add next node from same list
        while heap:
            # Get the node with minimum value
            val, node_id, min_node = heapq.heappop(heap)
            
            # Add it to result
            current.next = min_node
            current = current.next
            
            # If there's a next node in the same list, add it to heap
            if min_node.next:
                heapq.heappush(heap, (min_node.next.val, next_id, min_node.next))
                next_id += 1
        
        return dummy.next

# Helper functions for testing
def create_linked_list(arr):
    """Create a linked list from array"""
    if not arr:
        return None
    
    head = ListNode(arr[0])
    current = head
    for val in arr[1:]:
        current.next = ListNode(val)
        current = current.next
    return head

def linked_list_to_array(head):
    """Convert linked list to array for easy verification"""
    result = []
    current = head
    while current:
        result.append(current.val)
        current = current.next
    return result

def print_linked_list(head):
    """Print linked list in readable format"""
    values = linked_list_to_array(head)
    print(" -> ".join(map(str, values)) if values else "Empty list")

# Test the implementation
if __name__ == "__main__":
    solution = Solution()
    
    # Test case 1: Multiple sorted lists
    print("Test Case 1:")
    lists = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    
    print("Input lists:")
    for i, lst in enumerate(lists):
        print(f"List {i+1}: ", end="")
        print_linked_list(lst)
    
    result = solution.mergeKLists(lists)
    print("Merged result (custom heap): ", end="")
    print_linked_list(result)
    
    # Test case 2: Using heapq implementation
    print("\nTest Case 2 (using heapq):")
    lists2 = [
        create_linked_list([1, 4, 5]),
        create_linked_list([1, 3, 4]),
        create_linked_list([2, 6])
    ]
    
    result2 = solution.mergeKListsHeapq(lists2)
    print("Merged result (heapq): ", end="")
    print_linked_list(result2)
    
    # Test case 3: Empty and single element lists
    print("\nTest Case 3:")
    lists3 = [
        create_linked_list([]),
        create_linked_list([1]),
        create_linked_list([])
    ]
    
    result3 = solution.mergeKLists(lists3)
    print("Merged result (with empty lists): ", end="")
    print_linked_list(result3)