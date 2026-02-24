from collections import defaultdict, deque
from argparse import Namespace
import itertools
from indirect_connections import *
import json
"""
create a dictionary where the key is the shared words and the values are the sentences
compare sentences by splitting and using the set argument
"""


class GroupSentences:
    """
    Class divides sentences into interconnected groups
    """

    def __init__(self, sentences: list[str], task_num: int, threshold: int):
        """
        constructor for the group sentences class

        Args:
            sentences (list[str]): a list of sentences
            task_num (int): the number of the task
            threshold (int): the minimum amount of shared words two sentences need to have in 
            order to be considered connected
        """
        self.__sentences: list[str] = sentences
        self.__threshold: int = threshold
        self.__task_num: int = task_num

    @staticmethod
    def check_task_requirements(args: Namespace) -> bool:
        """
        Static function that checks if the required arguments exist and are valid

        Args:
            args (Namespace): the input arguments

        Returns:
            bool: if the argument exists and is valid or not
        """

        return Utils.check_none_negative(args.threshold) if not Utils.check_file_exists(args.preprocessed) else True

    def __get_sentence_neighbors(self) -> dict[str, set[str]]:
        """
        Function gets the neighbors of each sentence 

        Returns:
            dict[str, set[str]]: a dict mapping a sentence to its neighbors
        """

        sentence_to_words = {s: set(s.split()) for s in self.__sentences}
        sentence_to_neighbors = defaultdict(set)

        for sentence1, sentence2 in itertools.combinations(self.__sentences, 2):
            shared_words = sentence_to_words[sentence1] & sentence_to_words[sentence2]

            if len(shared_words) >= self.__threshold:
                sentence_to_neighbors[sentence1].add(sentence2)
                sentence_to_neighbors[sentence2].add(sentence1)

        return sentence_to_neighbors

    def __get_component(self, sentence: str, component: list[str], sentence_to_neighbors: dict[str, set[str]], visited: set[str]) -> None:
        """
        A helper function that gets current component using BFS

        Args:
            sentence (str): the sentence to start from
            component (list[str]): a list of connected sentences
        """

        queue: deque[str] = deque()

        queue.append(sentence)
        visited.add(sentence)

        while queue:

            curr_sentence = queue.popleft()

            component.append(curr_sentence)

            for neighbor in sentence_to_neighbors[curr_sentence]:
                if neighbor not in visited:
                    visited.add(neighbor)

                    queue.append(neighbor)

    def __get_graph_components(self) -> list[list[str]]:
        """
        Function gets all the connected components of a graph

        Returns:
            list[list[str]]: a graph made out of connected component
        """

        sentence_to_neighbors = self.__get_sentence_neighbors()
        graph: list[list[str]] = []
        visited: set[str] = set()

        for sentence in self.__sentences:
            if sentence not in visited:
                component: list[str] = []
                self.__get_component(sentence, component,
                                     sentence_to_neighbors, visited)
                graph.append(component)

        return graph

    def get_task_output(self) -> str:
        """
        Function divides the sentences into connected components

        Returns:
            str: the output in JSON format
        """

        graph = self.__get_graph_components()
        graph = sorted(graph, key=lambda component: (
            len(component), component))

        output = {
            f"Question {self.__task_num}": {
                f"group Matches": [[f"Group {i + 1}", sorted([sentence.split() for sentence in graph[i]])] for i in range(len(graph))]
            }
        }

        return json.dumps(output, indent=4)
