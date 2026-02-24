from collections import defaultdict
from argparse import Namespace
import json
from utils import *


class PeopleMentionedCounter:
    def __init__(self, sentences: list[str], people: dict[str, list[str]], task_num: int) -> None:
        """
        A constructor for the people mentioned counter class

        Args:
            sentences (list[str]): a list of sentences
            people (dict[str, list[str]]): a dict that maps names to other names
            task_num (int): the number of the task
        """

        self.__sentences_list: list[str] = sentences

        self.__people_dict: dict[str, list[str]] = people

        self.__name_occurrences: dict[str, int] = defaultdict(int)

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
        # print(args._get_kwargs())
        return Utils.check_file_exists(args.names) if not Utils.check_file_exists(args.preprocessed) else True

    def get_occurrences(self) -> dict[str, int]:
        """
        Function counts the occurrences of a person in the sentences

        Returns:
            dict[str, int]: a dict mapping a person to the number of its occurrences
        """

        name_occurrences: dict[str, int] = defaultdict(int)
        for sentence in self.__sentences_list:
            for name, other_names in self.__people_dict.items():
                name_occurrences[name] += sum(sentence.count(curr_name)
                                              for curr_name in [name] + name.split() + other_names)
        return name_occurrences

    def get_task_output(self) -> str:
        """
        Function calculates the occurrences of people in the sentences

        Returns:
            str: the formatted output in JSON format
        """

        self.__name_occurrences = self.get_occurrences()

        mentions: list[list[str | int]] = [
            [name, occurrences] for name, occurrences in self.__name_occurrences.items() if occurrences]

        output = {
            f"Question {self.__task_num}": {
                "Name Mentions": sorted(mentions, key=lambda pair: pair[0])
            }
        }

        return json.dumps(output, indent=4)
