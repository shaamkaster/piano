def delete_node(head, key):
    if head is None:
        return head

    if head.data == key:
        return head.next

    current = head
    while current.next is not None:
        if current.next.data == key:
            current.next = current.next.next
            return head
        current = current.next

    return head
