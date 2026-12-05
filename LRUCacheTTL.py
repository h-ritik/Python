# variable TTL support
# TTL is refreshed only on PUT
# on GET, check expiry time and answer, don't modify heapq
# on PUT, first delete all expired keys (lazy deletion)
# lazy deletion keeps older value, check expiry time and value to delete a node if required 

import time
import heapq
from typing import Optional

class Node:
    def __init__(self, key=None, val=None, expiry_time=None):
        self.key = key
        self.val = val
        self.expiry_time = expiry_time
        self.prev: Optional["Node"] = None
        self.next: Optional["Node"] = None
        

class LRUCacheTTL:
    def __init__(self, capacity):
        if capacity <= 0:
            raise ValueError("capacity has to be greater than 0")
        self.head, self.tail = Node(), Node()
        self.head.next, self.tail.prev = self.tail, self.head
        self.mp = {}
        self.capacity = capacity
        # stores (expiry_time,key,value), minheap
        self.q = []

    def _unlink(self, node):
        prev = node.prev
        prev.next = node.next
        node.next.prev = prev

        node.prev = None
        node.next = None

    def _put_front(self, node):
        first = self.head.next
        self.head.next = node
        node.prev = self.head
        node.next = first
        first.prev = node

    def get(self, key):
        now = time.monotonic()
        node = self.mp.get(key)
        if not node:
            return -1
        
        self._unlink(node)
        #  if value is already expired
        if node.expiry_time <= now:
            del self.mp[key]
            return -1

        self._put_front(node)

        return node.val

    def put(self, key, value, ttl = 5):

        now = time.monotonic()
        while self.q and self.q[0][0] <= now:
            expired_time,expired_key = heapq.heappop(self.q)
            node = self.mp.get(expired_key)
            if node and node.expiry_time == expired_time:
                self._unlink(node)
                del self.mp[expired_key]


        if key in self.mp:
            node = self.mp[key]
            node.val = value
            node.expiry_time = now + ttl

            self._unlink(node)
            self._put_front(node)
            heapq.heappush(self.q,(node.expiry_time,key))
            return

        if len(self.mp) == self.capacity:
            last = self.tail.prev
            self._unlink(last)
            del self.mp[last.key]

        node = Node(key, value,now+ttl)
        heapq.heappush(self.q,(node.expiry_time,key))
        self.mp[key] = node
        self._put_front(node)



if __name__ == "__main__":
    cache = LRUCacheTTL(2)
    cache.put("A",1,ttl=1)
    cache.put("B",2,ttl=2)

    print(cache.get("A"))
    print(cache.get("B"))
    time.sleep(1.5)
    print(cache.get("A"))
    print(cache.get("B"))
    time.sleep(1)
    print(cache.get("A"))
    print(cache.get("B"))
    


    # cache.put("B",1)
    # cache.put("C",3)
    # print(cache.get("A"))
    # print(cache.get("B"))
    # print(cache.get("C"))
