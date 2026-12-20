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

    def autocomplete(self, prefix: str, limit: int = 6) -> list[str]:
        node = self.root
        for char in prefix:
            if char not in node.children:
                return [] #prefix not found
            node = node.children[char]

        results = []
        self.collect_words(node, prefix, results)
        results.sort(key=lambda x: x[1], reverse=True) #sort by frequency
        return [word for word, freq in results[:limit]]
    
    def _collect_words(self, node: TrieNode, prefix: str, results: list): #gathers all the complete words
        if node.freq > 0:
            results.append((prefix, node.freq))
        for char, child_node in node.children.items():
            self._collect_words(child_node, prefix + char, results)

def autocorrect_word(word: str, word_freq: dict[str, int], max_distance: ont = 2) -> tuple[str, int]:
    #finds the closest word
    word = word.lower()
    best_word = word
    best_distance =  max_distance + 1

    for candidate in word_freq:
        distance = levenshtein_distance(word, candidate)
        if distance < best_distance:
            best_distance = distance
            best_word = candidate

    return best_word, best_distance

def autocorrect_query(query: str, word_freq: dict [str, int]) -> tuple[str, bool]:
    query = query.lower()
    if query in word_freq:
        return query, False #no correction needed

    corrected, distance = autocorrect_word(query, word_freq, max_distance=2)
    
    if distance <= 2:
        return corrected, True #correction made
    else:
        return query, False #no suitable correction found)