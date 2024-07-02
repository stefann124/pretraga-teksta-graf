import pickle
import Searcher
import Displayer
import Extraction


def options():
    print("choose an option:")
    print("1. make a search")
    print("2. edit the pagination")
    print("3. save the graph")
    print("4. quit")


def input_check():
    while True:
        try:
            choice = int(input())
            if choice < 1 or choice > 4:
                print("Invalid choice, try again")
            else:
                return choice
        except ValueError:
            print("Invalid choice, try again")


def edit_paginator():
    print("Enter the new value for the paginator")
    try:
        new_value = int(input())
    except ValueError:
        print("Invalid input, try again")
        return
    displayer.pagination = new_value
    print("Paginator changed to: ", new_value)


def option_search():
    print("Enter the word you want to search")
    word = input()
    return word


if __name__ == "__main__":

    graph = Extraction.loading()
    searcher = Searcher.Searcher(graph)
    displayer = Displayer.Displayer(searcher)

    while True:
        options()
        choice = input_check()
        if choice == 1:
            repeat = True
            while repeat:
                repeat = False
            
                display = searcher.search_upper(option_search())
                if display == "Display allowed":

                    displayer.display_results()
                    repeat = displayer.did_you_mean()

        elif choice == 2:
            edit_paginator()
        elif choice == 3:
            with open("graph.pkl", "wb") as f:
                pickle.dump(graph, f)
            print("Graph saved to graph.pkl")
        elif choice == 4:
            break
    print("Goodbye!")

    Extraction.create_highlighted_pdf(searcher.prepare_for_pdf(), "search_results_4.pdf")


def potential_display(search_answer):
    pass
