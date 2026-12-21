def reverse_chain(head):
    if head is None:
        return None
    new_head = None
    tail = None
    while head is not None:
        prev, last = None, head
        while last.next is not None:
            prev, last = last, last.next
        if prev is None:
            head = None
        else:
            prev.next = None
        if new_head is None:
            new_head = last
        else:
            tail.next = last
        tail = last
    return new_head
