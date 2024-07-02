import re


class Vertex:
    __slots__ = '_element', '_id', '_text_trie', '_shallow_points', '_points'

    def __init__(self, id, element=None):
        self._element = element
        self._id = id
        self._text_trie = Trie()
        self._shallow_points = 0
        self._points = 0
        
        if element is not None:
            self.add_text(element)

    @property
    def element(self):
        return self._element
    
    @property
    def id(self):
        return self._id
    
    @property
    def shallow_points(self):
        return self._shallow_points
    
    @property
    def points(self):
        return self._points
    
    @shallow_points.setter
    def shallow_points(self, value):
        self._shallow_points = value
    
    @points.setter
    def points(self, value):
        self._points = value

    @property
    def text_trie(self):
        return self._text_trie

    def __hash__(self):
        return hash(self._element)
    
    def __str__(self):
        return str(self._element)
    
    def __eq__(self, other):
        return self._element == other.element
    
    def add_text(self, text):
        words = self.clean_text(text).split()
        for position, word in enumerate(words):
            self._text_trie.insert(word, position)

        self._element = self.clean_text(text)

    def clean_text(self, text):
        cleaned_text = text.replace('\n', ' ')
        cleaned_text = re.sub(r'-(\s*\n\s*)', '', cleaned_text)
        return cleaned_text


class Edge:
    __slots__ = '_origin', '_destination', '_element'

    def __init__(self, origin, destination, element):
        self._origin = origin
        self._destination = destination
        self._element = element

    @property
    def origin(self):
        return self._origin

    @property
    def destination(self):
        return self._destination

    @property
    def element(self):
        return self._element
    
    def __hash__(self):
        return hash((self._origin, self._destination)) 
    
    def __str__(self):
        return f"({self._origin} -> {self._destination})"
    
    def endpoints(self):
        return (self._origin, self._destination)
    
    def has_vertex(self, vertex):
        return vertex == self._origin or vertex == self._destination
    
    def opposite(self, vertex):
        if not isinstance(vertex, Vertex):
            raise ValueError("vertex is not a Vertex")

        if vertex == self._origin:
            return self._destination
        elif vertex == self._destination:
            return self._origin
        else:
            raise ValueError("vertex is not incident to edge")
        
    
class Graph:

    def __init__(self, directed=False):
        self._outgoing = {}
        self._incoming = {} if directed else self._outgoing
        self._vertices = {}
        self._all_words_trie = Trie()

    @property
    def all_words_trie(self):
        return self._all_words_trie

    def is_directed(self):
        return self._incoming is not self._outgoing

    def vertex_count(self):
        return len(self._outgoing)

    def vertices(self):
        return self._outgoing.keys()

    def edge_count(self):
        total = sum(len(self._outgoing[v]) for v in self._outgoing)
        return total if self.is_directed() else total // 2

    def edges(self):
        result = set()
        for secondary_map in self._outgoing.values():
            result.update(secondary_map.values())
        return result

    def get_edge(self, u, v):
        return self._outgoing[u].get(v)

    def degree(self, vertex, outgoing=True):
        adj = self._outgoing if outgoing else self._incoming
        return len(adj[vertex])

    def incident_edges(self, vertex, outgoing=True):
        adj = self._outgoing if outgoing else self._incoming
        for edge in adj[vertex].values():
            yield edge

    def insert_vertex(self, id, element=None):
        v = Vertex(id, element)
        self.add_text(element)
        self._outgoing[v] = {}
        if self.is_directed():
            self._incoming[v] = {}

        self._vertices[id] = v
        return v
    
    def add_text(self, text):
        words = self.clean_text(text).split()
        for position, word in enumerate(words):
            self._all_words_trie.insert(word, position)

    def clean_text(self, text):
        # Replace \n with space
        cleaned_text = text.replace('\n', ' ')
        
        # Handle special case: word split across lines with "-"
        cleaned_text = re.sub(r'-(\s*\n\s*)', '', cleaned_text)
        
        return cleaned_text

    def insert_edge(self, u, v, element=None):
        e = Edge(u, v, element)
        self._outgoing[u][v] = e
        self._incoming[v][u] = e

    def remove_vertex(self, vertex):
        for edge in list(self.incident_edges(vertex)):
            self.remove_edge(edge)  # remove all incident edges
        # just because there is an outgoing doesnt mean there is an incoming
        # it removes all the outgoing ones

        del self._outgoing[vertex]
        if self.is_directed():
            for edge in list(self.incident_edges(vertex, False)):
                self.remove_edge(edge)
            del self._incoming[vertex]
            # this one removes all the incoming ones
            # so it is clear!
        else:
            del self._incoming[vertex]

        self._vertices.pop(vertex.id)

    def remove_edge(self, edge):
        del self._outgoing[edge.origin][edge.destination]  # remove edge from outgoing map
        del self._incoming[edge.destination][edge.origin]  # remove edge from incoming map

    def __str__(self):
        result = []
        for v in self.vertices():
            result.append(str(v))
            for e in self.incident_edges(v):
                result.append(f"  {str(e)}")
        return "\n".join(result)

    def initialize_vertices(self, page_dictionary):
       
        for page_num, text in page_dictionary.items():
            text = text.replace("ﬁ", "fi")
            self.insert_vertex(page_num, text)

    def initialize_edges(self):
        for vertex in self.vertices():
            words = vertex.element.split()
            for i in range(len(words) - 1):
                current_word = words[i]
                if current_word.lower() == "page":
                    # check if the next word is a number
                    next_word = words[i+1]
                    if next_word.isdigit():
                        page_num_next = int(next_word)
                        if page_num_next in self._vertices:
                            self.insert_edge(vertex, self._vertices[page_num_next + 22])
                            # print(f"Inserted edge from {vertex} to {self._vertices[page_num_next + 22]}")
                            # #+22 because thats the difference between pdf pages,
                            # and actual written pages, pdf is +22 forward!!!!
                        else:
                            pass
                            # print(f"Page {page_num_next} not found in the graph")

    def highest_popularity_words(self, word, max_results=5):
        return self._all_words_trie.autocomplete(word, max_results)


class TrieNode:
    def __init__(self):
        self.children = {}
        self.is_end_of_word = False
        self.count = 0
        self.positions = []


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word, position):
        current = self.root
        word = word.lower()  # SVAKA UBACENA RIJEC JE LOWERCASE SADA!!!!!!!!!!!!
        for letter in word:
            if letter not in current.children:
                current.children[letter] = TrieNode()
            current = current.children[letter]
        current.is_end_of_word = True
        current.count += 1
        current.positions.append(position)

    def search(self, word):
        word = word.lower()
        current = self.root
        for letter in word:
            if letter not in current.children:
                return False, 0, []
            current = current.children[letter]
        return current.is_end_of_word, current.count, current.positions

    def starts_with(self, prefix):
        current = self.root
        for letter in prefix:
            if letter not in current.children:
                return False
            current = current.children[letter]
        return True
    
    def autocomplete(self, prefix, max_results=5):
        # Traverse the Trie to the end of the prefix
        current = self.root
        for letter in prefix.lower():
            if letter not in current.children:
                return []  # No words found with this prefix
            current = current.children[letter]
        
        # Perform DFS to find all words starting with the prefix
        results = []
        self._dfs(current, prefix.lower(), results)
        
        # Sort results by count (popularity) in descending order
        results.sort(key=lambda x: x[1], reverse=True)
        
        # Return the top max_results words
        return results[:max_results]

    def _dfs(self, node, prefix, results):
        if node.is_end_of_word:
            results.append((prefix, node.count))
        
        for letter, child_node in node.children.items():
            self._dfs(child_node, prefix + letter, results)

    def modified_autocomplete(self, prefix):
        current_prefix = prefix
        while current_prefix:
            results = self.autocomplete(current_prefix)
            if results:
                return results
            current_prefix = current_prefix[:-1]  # Shorten the prefix by one letter
        return []  # No results found for any prefix of the input
