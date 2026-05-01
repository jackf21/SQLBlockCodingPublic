# Linked list node
class Node:
    def __init__(self, data):
        self.data = data
        self.previous = None
        self.next = None
        self.child = None
        self.parent = None

    def get_first_node(self):
        current = self
        while current.previous is not None:
            current = current.previous
        return current

    # Returns the last node in the linked list
    def get_last_node(self):
        current = self
        while current.next is not None:
            current = current.next
        return current

    # Returns a list of all nodes after a given starting node (ignores starting node as it should always be a start box)
    def get_all_children(self):
        nodes = []
        current = self
        while current.next is not None:
            current = current.next
            #print(current.data)
            nodes.append(current.data)
        return nodes
