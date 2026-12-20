class TrieNode:
    def __init__(self):
        self.children = {} #character into TrieNode
        self.freq = 0 # frequency of word ending here

class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str, freq: int) -> None:
        node = self.root
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()
            node = node.children[char]
        node.freq = freq