import itertools
from argparse import Namespace
import json
from utils import *
from collections import defaultdict


class DirectConnections:
    def __init__(self, sentences: list[str], people: dict[str, list[str]], task_num: int, window_size: int, threshold: int) -> None:
        """
        Constructor for direct connections class
        Args:
            sentences (list[str]): a list of sentences
            people (dict[str, list[str]]): a dictionary of people's names and other names
            task_num (int): the number of the task
            window_size (int): a sentences window size
            threshold (int): the minimum amount of windows two people need to be in in order to be considered connected
            have to be in in order to be considered connected
        """

        if window_size > len(sentences):
            raise ValueError("Invalid input")

        self.__sentences: list[str] = sentences
        self.__people: dict[str, list[str]] = people
        self.__window_size: int = window_size
        self.__threshold: int = threshold
        self.__direct_connections: list[tuple[str, str]] = list()
        self.__task_num = task_num

    @staticmethod
    def check_task_requirements(args: Namespace) -> bool:
        """
        Static function that checks if the required arguments exist and are valid

        Args:
            args (Namespace): the input arguments

        Returns:
            bool: if the argument exists and is valid or not
        """

        return Utils.check_none_negative(args.windowsize) and Utils.check_none_negative(args.threshold) and \
            (Utils.check_file_exists(args.names)
             if not Utils.check_file_exists(args.preprocessed) else True)

    def get_direct_connections(self) -> list[tuple[str, str]]:
        """
        function gets all the connections between people
        people are considered connected it they appear in the threshold or more windows

        Returns:
            list[tuple[str, str]]: a list of connected people
        """

        if self.__window_size == 0:
            return []

        windows = {i: self.__sentences[i:i+self.__window_size]
                   for i in range(len(self.__sentences) - self.__window_size + 1)}

        people_to_window_num = {person: set(window for window, sentences in windows.items() if any(Utils.check_contains(
            name, sentence) for name in [person] + person.split() + self.__people[person] for sentence in sentences))
            for person in self.__people}

        return [(person1, person2) for person1, person2 in itertools.combinations(people_to_window_num, 2)
                if len(people_to_window_num[person1] & people_to_window_num[person2]) >= self.__threshold]

    def get_task_output(self) -> str:
        """
        Function gets the direct connections and returns the formatted output

        Returns:
            str: the output in JSON format
        """

        self.__direct_connections = self.get_direct_connections()

        output = {
            f"Question {self.__task_num}": {
                f"Pair Matches": sorted([sorted([pair[0].split(), pair[1].split()]) for pair in self.__direct_connections])
            }
        }

        return json.dumps(output, indent=4)
