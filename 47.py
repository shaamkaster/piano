# create queue
queue = []

# add elements (enqueue)
queue.append('A')
queue.append('B')
queue.append('C')

# print queue
print(queue)        # ['A', 'B', 'C']

# access front element
front = queue[0]
print(front)        # A

# remove element (dequeue)
removed = queue.pop(0)
print(removed)      # A

# print queue again
print(queue)        # ['B', 'C']

# iterate through queue
for item in queue:
    print(item)
