class Node:
    def __init__(self, data):
        self.data = data
        self.hash = hash(data)
        self.next = None


node1 = Node('Scooby')
node2 = Node('Tom')
node3 = Node('Jerry')

node1.next = node2
node2.next = node3


current = node1
while current:
    print(f"Data: {current.data} | Hash: {current.hash}")
    current = current.next
