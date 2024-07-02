from operator import le


class Displayer:
    def __init__(self, searcher):
        self._searcher = searcher
        self._positioned_results = searcher.results_positioned
        self._pagination = 10

    @property
    def pagination(self):
        return self._pagination
    
    @pagination.setter
    def pagination(self, value):
        self._pagination = value

    def display_results(self):
        self._positioned_results = self._searcher.results_positioned
        current_result = 0
        overal_result_number = 1
        print("Results from:", overal_result_number, " to:", overal_result_number + self._pagination - 1)
        for vertex in self._positioned_results:
            for result in self._positioned_results[vertex]:  # sad imam jednu stvar za highlightovanje u obliku [x,x,x]
                print("Result number: ", overal_result_number, "Page: ", vertex.id)
                overal_result_number += 1
                self.single_result_display(vertex.element, result)
                current_result += 1
                if current_result == self._pagination:
                    current_result = 0
                    print("Press enter to continue or q to quit")
                    if input() == "q":
                        return
                    else:
                        print("Results from:", overal_result_number, " to:",
                              overal_result_number + self._pagination - 1)

    def single_result_display(self, page_content, word_positions):
        words_per_line = 15
        dots_at_beginning = False
        dots_at_end = False
        if len(word_positions) == 0:
            return
        if len(word_positions) > words_per_line:
            words_per_line = len(word_positions)

        # u word positions imam poredjane po velicini

        word_addon = (words_per_line - len(word_positions))//2
        all_words = page_content.split()
        first_word = word_positions[0] - word_addon
        if first_word < 0:
            first_word = 0
        else:
            dots_at_beginning = True
        last_word = word_positions[-1] + word_addon
        if last_word > len(all_words) - 1:
            last_word = len(all_words) - 1  # poslednji element
        else:
            dots_at_end = True

        printing_indexes = list(range(first_word, last_word + 1))
        highlighted_indexes = word_positions
        self.single_result_display_printer(dots_at_beginning, dots_at_end, printing_indexes, highlighted_indexes,
                                           all_words)

    def single_result_display_printer(self, dots_at_beginning, dots_at_end, printing_indexes,
                                      highlighted_indexes, all_words):
        if dots_at_beginning:
            print("...", end=" ")
        for i in printing_indexes:
            if i in highlighted_indexes:
                print(f"\033[1;31;40m{all_words[i]}\033[m", end=" ")
            else:
                print(all_words[i], end=" ")
        if dots_at_end:
            print("...", end=" ")
        print("\n")

    def did_you_mean(self):
        query = self._searcher.original_query
        search_results = self.initialize_real_search_results(self._searcher.results)
        graph = self._searcher.graph
        if len(search_results) < 3:
            suggestions = []
            for word in query.split():
                # Find the most similar word in length and frequency
                similar_word = self.find_similar_word(word)
                if similar_word:
                    suggestions.append(similar_word)
            
            if suggestions:
                print("Did you mean:", " ".join(suggestions), "?")
                return True
            else:
                print("No suggestions found.")
                return False

    def find_similar_word(self, word):
        similar_words = self._searcher.graph.all_words_trie.modified_autocomplete(word)
        # Filter and sort the results based on length similarity and frequency
        if similar_words:
            similar_words.sort(key=lambda x: (abs(len(word) - len(x[0])), -x[1]))
            return similar_words[0][0]  # Return the most similar word
        return word

    def initialize_real_search_results(self, search_results):
        real_results = {}
        for vertex in search_results:
            if vertex.shallow_points > 0:
                real_results[vertex] = []

        return real_results


        