import re
import copy


class Searcher:
    def __init__(self, graph):
        self._graph = graph
        self._results = []
        self._results_positioned = {}
        self._is_logical = False
        self._clear_tokens = {}
        self._tokens = {}
        self._has_phrases = False
        self._phrases = {}
        self._phrase_key = 0
        self._acceptable_positions = {}
        self._original_query = ""

    # this function looks for all words alone, and then also in a sentence
    # it will return a list of all the vertices that contain the word
    # there will be another for "phrases"
    @property
    def results(self):
        return self._results
    
    @property
    def results_positioned(self):
        return self._results_positioned
    
    @property
    def original_query(self):
        return self._original_query
    
    @property
    def graph(self):
        return self._graph  

    def search(self, query):
        results = []

        words = query.split()
        words_dict = self.words_dictionary(words)
        for vertex in self._graph.vertices():
            vertex_shallow_points = 0
            words_dict = self.words_dict_reset(words_dict)
            i = 0
            
            for word in words:

                is_present, count, positions = vertex.text_trie.search(word)
                vertex_shallow_points += count  # poveca za svaku rijec
                words_dict[i].extend(positions)
                i += 1

            if vertex.id == 31:
                print("id: ", vertex.id)
                print(words_dict)

            if self.is_acceptable_result(words_dict):
                self._results.append(vertex)
                self._results_positioned[vertex] = copy.deepcopy(words_dict)
                # print(words_dict)
                # print("id: ", vertex.id, "words list", self._results_positioned[vertex])
            vertex_shallow_points += self.words_dict_extra(words_dict)  
            vertex.shallow_points = vertex_shallow_points

    def words_dictionary(self, words):
        words_dict = {}
        # keys will be umbers starting from 0, first element the size of each word
        for i in range(len(words)):
            words_dict[i] = [len(words[i])]  # first element is the size of the word

        print(words_dict)
        return words_dict

    def words_dict_reset(self, words_dict):
        for key in words_dict:
            words_dict[key] = [words_dict[key][0]]  # resetuje sve pozicije
        return words_dict

    def words_dict_extra(self, words_dict):
        # sada onu rekurzivnu zelim da pozovem za svaku poziciju svake rijeci
        extra_points = 0
        for key in words_dict:
            for position in words_dict[key][1:]:
                new_points = self.words_dict_e_helper_words(words_dict, key, position)
                extra_points += new_points

        return extra_points

    def words_dict_e_helper(self, words_dict, current_word_key, current_position):  # position dir broj?!
        # ideja je da za trenutnu poziciju provjeravam sve ostale sledece rijeci i ako se pokaze pozitiv

        next_word_key = current_word_key + 1
        if next_word_key == len(words_dict):
            return 0
        next_word_positions = words_dict[next_word_key][1:]
        current_word_length = words_dict[current_word_key][0]
        for position in next_word_positions:
            if position == current_position + current_word_length + 1:  # +1 jer je razmak
                # sada moram da provjerim da li je ovo zadnja rijec
                if next_word_key == len(words_dict) - 1:  # ako je poklopljeno sa zadnjom vrati ovako, to je cak i ok
                    return 20
                else:
                    return 0,3 + self.words_dict_e_helper(words_dict, next_word_key, position)
                # poenta je da ocu 0,3+ jer je doslo do pokalapnja, ali da ocu samo zadnju rijec mago bi +0,3
        return 0
    
    def words_dict_e_helper_words(self, words_dict, current_word_key, current_position):
        if len(words_dict) == 1:
            return 20

        next_word_key = current_word_key + 1
        if next_word_key == len(words_dict):
            return 0
        next_word_positions = words_dict[next_word_key][1:]
        current_word_length = words_dict[current_word_key][0]
        for position in next_word_positions:
            if position == current_position + 1:
                if next_word_key == len(words_dict) - 1:
                    print("naso 20")
                    return 20
                    
                else:
                    extra_point = self.words_dict_e_helper_words(words_dict, next_word_key, position)
                    total = 0.3 + extra_point
                    
                    return total
        return 0

    def search_upper(self, query):
        self.search_cleanup()  # uvijek spremno ispocetka
        # Initialize the search results
        temporary_results = []
        # query = query.lower()
        resulting_information = self.check_search_query(query)
        if resulting_information == "autocomplete":
            return "Display not allowed"
        elif resulting_information == "invalid logical query":
            return "Display not allowed"
        elif resulting_information == "valid logical query":
            query = " ".join(self._clear_tokens.values())
        elif resulting_information == "valid phrases tokenize":
            query = self.tokenize_with_phrases(query)
        elif resulting_information == "Invalid phrases":
            return "Display not allowed"

        self._original_query = query
        self.search(query)

        for vertex in self._graph.vertices():

            vertex.points = vertex.shallow_points

            # check for links
            for edge in self._graph.incident_edges(vertex, False):
                vertex.points = vertex.points + 8
                neighbor = edge.opposite(vertex)
                vertex.points += neighbor.shallow_points * 0.3
        
        for vertex in self._results: 
            if vertex.points > 0:
                temporary_results.append(vertex)

        self._results = temporary_results
        self._results.sort(key=lambda vertex: vertex.points, reverse=True)
        self.prepare_results_positioned()
        self.finalize_results_positioned()
        # print(self._results_positioned)
        return "Display allowed"

    def is_acceptable_result(self, words_list):
        if not self._is_logical and not self._has_phrases:
            return True
        
        if self._has_phrases:
            self.initialize_acceptable_positions(words_list)  # UVIJEK RESETUJ
            is_acceptable = self.check_all_phrases(words_list)
            return is_acceptable

        if not self._is_logical:
            return True
        # since it is a proper logical query, I will check it against words_list:
        is_acceptable = self.evaluate_logical_acceptance(words_list)
        return is_acceptable

    def check_phrases(self, words_list, phrases_list):
        # dake phrase list je lista lista, gdje su unutar svake liste brojevi rijeci koje su dio fraze
        for phrase in phrases_list:
            phrase_is_present = False
            for first_word_position in words_list[phrase[0]][1:]:
                if self.check_phrases_helper(words_list, first_word_position, phrase[0]+1, phrase):
                    phrase_is_present = True
                    break
            if not phrase_is_present:
                return False

        return True

    def check_phrases_helper(self, words_list, current_position, next_word_key, phrase_list):
        # i deja je da za trenutnu poziciju provjeravam sve ostale sledece rijeci i ako se pokaze pozitiv
        if next_word_key == phrase_list[-1] + 1:  # ako je doslo do kraja fraze i sve je bilo tacno
            return True
        next_word_positions = words_list[next_word_key][1:]
        for position in next_word_positions:
            if position == current_position + 1:  # go on then
                return self.check_phrases_helper(words_list, position, next_word_key + 1, phrase_list)
        return False

    def prepare_results_positioned(self):
        for vertex in self._results_positioned:
            positions_list = self._results_positioned[vertex]
            combined_positions = []
            for key in positions_list:
                combined_positions.extend(positions_list[key][1:])
            combined_positions.sort()  # najmanji broj prvo
            self._results_positioned[vertex] = combined_positions

    def group_results_positined(self):
        pass

    def create_word_position_groupings(self, words_list):
        list_of_groups = []
        single_group = []
        for index in range(len(words_list)):
            if index == 0 or single_group == [] or words_list[index] == single_group[-1] + 1:
                single_group.append(words_list[index])
                
            else:
                list_of_groups.append(single_group)
                single_group = [words_list[index]]

            if index == len(words_list) - 1:
                list_of_groups.append(single_group)
        
        return list_of_groups

    def finalize_results_positioned(self):
        new_dict = {}
        for vertex in self._results:
            new_dict[vertex] = self.create_word_position_groupings(self._results_positioned[vertex])
        
        self._results_positioned = new_dict

    def check_search_query(self, query):
        is_autocomplete, words_dict = self.check_autocomplete(query)
        if is_autocomplete:
            self.display_autocomplete(words_dict)
            return "autocomplete"
        
        contains_phrases, phrases = self.contains_phrases(query)
        if contains_phrases:
            if not self.are_phrases_legal(phrases):
                print("Invalid phrases")
                return "Invalid phrases"
            else:  # the phrases ARE LEGAL
                self._has_phrases = True
                return "valid phrases tokenize"

        # check if it is a logical query
        if self.is_logical_query(query):
            # check if it is a valid logical query
            if not self.is_valid_logical_query(query):
                print("Invalid logical query")
                return "invalid logical query"
            else:  # it is a logical query: have to initialize tokens
                self._tokens = self.parse_query(query)
                self.turn_not_into_binary()  # NOT turns into AND NOT
                self.only_words(self._tokens)  # this way the positions remain true to their nature
                self.initialize_logical_operators()  # lowercases all the logical tokens
                return "valid logical query"

    def display_autocomplete(self, autocomplete_dict):
        for key in autocomplete_dict:
            print("Autocompletes for word: ", key, end=" ")
            print(autocomplete_dict[key])

    def check_autocomplete(self, query):
        is_autocomplete = False
        words_to_auto_complete = []
        words = query.split()
        for word in words:
            if word[-1] == "*":
                is_autocomplete = True
                words_to_auto_complete.append(word[:-1])

        if not is_autocomplete:
            return False, None
        else:
            all_autocompletions = self.autocomplete_words(words_to_auto_complete)
            final_dict = {}
            i = 0
            for word in words_to_auto_complete:
                final_dict[word] = all_autocompletions[i]
                i += 1

        return True, final_dict

    def autocomplete_words(self, words):
        autocomplete_reuslts = []
        for word in words:
            autocomplete_reuslts.append(self.autocomplete_word(word))

        return autocomplete_reuslts

    def autocomplete_word(self, word):
        return self._graph.highest_popularity_words(word)
        
    def search_cleanup(self):
        self._results = []
        self._results_positioned = {}
        self._is_logical = False
        self._clear_tokens = {}
        self._tokens = {}
        self._has_phrases = False
        self._phrases = {}
        self._phrase_key = 0
        self._acceptable_positions = {}

# za logicke operatore

    def is_logical_query(self, query):
        self._is_logical = bool(re.search(r'\b(AND|OR|NOT)\b|\(|\)', query))
        return self._is_logical

    def is_valid_logical_query(self, query):  # NOT IS BINARY I WILL FIRST CHECK USER INPUT THEN PREPROCESS IT
        tokens = re.findall(r'\w+|AND|OR|NOT|\(|\)', query)
        stack = []

        prev_token = ""
        for token in tokens:
            if token in {"AND", "OR"}:
                if prev_token in {"AND", "OR", "NOT", "", "("}:
                    return False
            elif token == "NOT":

                if prev_token in {"AND", "OR", "NOT", "", "("}:
                    return False
            elif token == "(":
                stack.append(token)
            elif token == ")":
                if not stack or stack.pop() != "(":
                    return False
            else:
                if prev_token == ")":
                    return False

                if prev_token not in {"AND", "OR", "NOT", "", "("}:
                    return False
        
            prev_token = token

        if stack:
            return False

        if prev_token in {"AND", "OR", "NOT"}:
            return False

        return True

    def parse_query(self, query):
        tokens = re.findall(r'\w+|AND|OR|NOT|\(|\)', query)
        return tokens

    def only_words(self, tokens):
        clear_tokens = {}
        for i in range(len(tokens)):
            if tokens[i] not in {"AND", "OR", "NOT", "(", ")"}:
                clear_tokens[i] = tokens[i]
        self._clear_tokens = clear_tokens
        return clear_tokens

    def evaluate_logical_acceptance(self, words_list):
        i = 0
        for key in self._clear_tokens:
            if words_list[i][1:]:
                self._tokens[key] = "True"
            else:
                self._tokens[key] = "False"

            i = i + 1

        is_acceptable = eval(" ".join(self._tokens))
        return is_acceptable

    def initialize_logical_operators(self):
        for i in range(len(self._tokens)):
            if self._tokens[i] == "OR":
                self._tokens[i] = "or"
            elif self._tokens[i] == "AND":
                self._tokens[i] = "and"
            elif self._tokens[i] == "NOT":
                self._tokens[i] = "not"
                
    def turn_not_into_binary(self):
        positions_to_inset = []
        for i in range(len(self._tokens)):
            if self._tokens[i] == "NOT":
                positions_to_inset.append(i)

        for i in positions_to_inset:
            self._tokens.insert(i, "AND")

# ZA FRAZE:

    def contains_phrases(self, query):
        phrases = re.findall(r'\"(.+?)\"', query)
        if phrases == []:
            return False, None
        else:
            self._has_phrases = True
            return True, phrases

    def are_phrases_legal(self, phrases):  # ZA PROVJERU LEGALNOSTI I EXZISTENCIJE
        for phrase in phrases:
            if not self.is_phrase_legal(phrase):
                return False
        return True
    
    def is_phrase_legal(self, phrase):  # ZA PROVJERU LEGALNOSTI I EXZISTENCIJE
        words = phrase.split()
        for word in words:
            if word in {"AND", "OR", "NOT", "(", ")"}:
                return False
        return True

    def tokenize_with_phrases(self, query):
        pattern = r'(\w+|"[^"]*")'
        tokens = re.findall(pattern, query)
        # Remove double quotes from phrases
        only_words = []
        for token in tokens:
            if token[0] == '"' and token[-1] == '"':
                token = token[1:-1]  # remove the quotes
                all_token_words = token.split()
                list_of_positions = []
                for word in all_token_words:
                    only_words.append(word)
                    list_of_positions.append(only_words.index(word))
                self._phrases[self._phrase_key] = list_of_positions  # sacuvaj pozicije svih rijeci fraze
                self._phrase_key += 1  # pripremi kljuc za sledecu fazu

            else:
                only_words.append(token)
        self.initialize_acceptable_positions(only_words)
        # return a string combination of only words with spaces between them
        return " ".join(only_words)

    def check_all_phrases(self, words_dict):
        for key in self._phrases:
            phrase = self._phrases[key]
            if not self.check_phrase(phrase, words_dict):
                return False

        self.update_words_list_phrases(words_dict)
        return True

    def check_phrase(self, phrase, words_dict):
        first_word = phrase[0]
        phrase_is_present_at_all = False

        for first_word_position in words_dict[first_word][1:]:
            phrase_is_present_currently = False
            their_positions = []
            their_positions.append(first_word_position)
            if self.check_phrase_lower(phrase, words_dict, first_word + 1, their_positions):
                phrase_is_present_at_all = True
                self.save_acceptable_positions(phrase, their_positions)

        return phrase_is_present_at_all

    def check_phrase_lower(self, phrase, words_dict, current_word_index, correct_phrase_positions):
        
        if current_word_index == phrase[-1] + 1:  # ako je doslo do kraja fraze i sve je bilo tacno
            return True

        position_of_next_word = correct_phrase_positions[-1] + 1
        if words_dict[current_word_index][1:].count(position_of_next_word) == 1:
            correct_phrase_positions.append(position_of_next_word)
            return self.check_phrase_lower(phrase, words_dict, current_word_index + 1, correct_phrase_positions)

    def save_acceptable_positions(self, phrase, list_of_positions):
        for i in range(len(phrase)):
            self._acceptable_positions[phrase[i]].append(list_of_positions[i])

    def initialize_acceptable_positions(self, words_list):  # ovo ce biti pozvano samo ako su fraze prisutne
        for key in self._phrases:
            for word_position_in_queue in self._phrases[key]:
                self._acceptable_positions[word_position_in_queue] = []

    def update_words_list_phrases(self, words_list):
        for key in self._acceptable_positions:
            words_list[key] = [words_list[key][0]]
            for acceptable_position in self._acceptable_positions[key]:
                words_list[key].append(acceptable_position)
        return words_list

    def prepare_for_pdf(self, number=10):
        i = 0
        results_for_sending = {}
        is_done = False
        for vertex in self._results:
            if is_done:
                break
            results_for_sending[vertex] = self.prepare_list_of_lists_for_pdf(self._results_positioned[vertex])
            for position in self._results_positioned[vertex]:
                i += 1
                if i == number:
                    is_done = True
                    break
        return results_for_sending

    def prepare_list_of_lists_for_pdf(self, list_of_lists):
        new_list = []
        for list in list_of_lists:
            for element in list:
                new_list.append(element)

        return new_list

        
    