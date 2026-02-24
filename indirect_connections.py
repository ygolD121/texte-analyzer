from direct_connections import *
from utils import *
from collections import defaultdict, deque
from argparse import Namespace
import json



class IndirectConnections:
    """
    Class finds indirect connections between people
    """

    def __init__(self, sentences: list[str], people: dict[str, list[str]], task_num: int, window_size: int, threshold: int,
                 maximal_distance: int, people_to_search: list[list[str]], direct_connections: list[tuple[str, str]]):
        """
        A constructor for the indirect connections class

        Args:
            sentences (list[str]): a list of sentences
            people (dict[str, list[str]]): a dictionary mapping a name to 
            task_num (int): the number of the task
            window_size (int): the size of the window in which two people
            need to mentioned in in order to be considered directly connected
            threshold (int): the minimum amount of windows two people need to be in in order to be considered connected
            maximal_distance (int): the maximal distance two people need to be in order to be considered connected
            people_to_search (list[list[str]]): a list of people that need to be checked to see if they are connected
            direct_connections (list[list[str]]): a list of people who are directly connected
        """

        if window_size and window_size > len(sentences):
            raise ValueError("Invalid input")

        self.__person_to_neighbors: dict[str, set[str]] = defaultdict(set)

        if direct_connections:
            self.__direct_connections: list[tuple[str,
                                                  str]] = direct_connections
        else:
            self.__direct_connections = DirectConnections(
                sentences, people, task_num, window_size, threshold).get_direct_connections()

        self.__maximal_distance: int = maximal_distance
        self.__people_to_search: list[list[str]] = [sorted(people)
                                                    for people in people_to_search]
        self.__question_num: int = task_num

        self.__get_people_neighbors()

    @staticmethod
    def check_task_requirements(args: Namespace) -> bool:
        """
        Static function that checks if the required arguments exist and are valid

        Args:
            args (Namespace): the input arguments

        Returns:
            bool: if the argument exists and is valid or not
        """

        return Utils.check_file_exists(args.pairs) and Utils.check_none_negative(args.maximal_distance) and \
            ((Utils.check_file_exists(args.names) and Utils.check_none_negative(args.windowsize) and
              Utils.check_none_negative(args.threshold))
             if not Utils.check_file_exists(args.preprocessed) else True)

    def __get_people_neighbors(self) -> dict[str, set[str]]:
        """
        Function gets all the neighbors (directly connected people)
        of every person

        Returns:
            dict[str, list[str]]: a dictionary mapping every person to its neighbors
        """

        for person1, person2 in self.__direct_connections:
            self.__person_to_neighbors[person1].add(person2)
            self.__person_to_neighbors[person2].add(person1)

        return self.__person_to_neighbors

    def check_connected(self, source_person: str, target_person: str, person_to_neighbors: dict[str, set[str]],
                        maximal_distance: int) -> bool:
        """
        Function uses BFS (Breadth-First Search) to check if two people are connected in a graph,
        BFS is preferred over DFS (Depth-First Search) because it explores connections level by level,
        minimizing search depth and avoiding unnecessary graph traversal

        Args:
            source_person (str): the person to start searching from
            target_person (str): the person we are trying to get to
            person_to_neighbors (dict[str, set[str]]): a dictionary that maps each person to the people directly connected to them
            maximal_distance (int): the maximal distance two people can have in order to be considered connected

        Returns:
            bool: if two people are connected or not
        """

        q: deque[tuple[str, int]] = deque()
        visited = set()

        q.append((source_person, 0))
        visited.add(source_person)

        while q:

            curr, distance = q.popleft()

            if curr == target_person:
                return True
            if distance > maximal_distance:
                return False

            for neighbor in person_to_neighbors[curr]:
                if neighbor not in visited:
                    q.append((neighbor, distance + 1))
                    visited.add(neighbor)
        return False

    def get_task_output(self) -> str:
        """
        Function returns the indirect connections between the needed people

        Returns:
            str: the formatted in JSON format
        """
        output = {
            f"Question {self.__question_num}": {
                f"Pair Matches": sorted([pair + [self.check_connected(pair[0], pair[1], self.__person_to_neighbors, self.__maximal_distance)]
                                         for pair in self.__people_to_search])
            }
        }

        return json.dumps(output, indent=4)
