import json
from argparse import Namespace
from utils import *


class BasicSearchEngine:
    def __init__(self, sentences: list[str], task_num: int, kseq_list: list[list[str]]):
        """
        A constructor for the basic search engine class

        Args:
            sentences (list[str]): a list of sentences
            task_num (int): the number of the task
            kseq_list (list[str]): a list of k length sequences
        """

        self.__sentences: list[str] = sorted(sentences)

        self.__kseq_keys: list[list[str]] = sorted(kseq_list)

        self.__search_engine: dict[str, list[str]] = {}

        self.__question_num: int = task_num

    @staticmethod
    def check_task_requirements(args: Namespace) -> bool:
        """
        Static function that checks if the required arguments exist and are valid

        Args:
            args (Namespace): the input arguments

        Returns:
            bool: if the argument exists and is valid or not
        """

        return Utils.check_file_exists(args.qsek_query_path) if not Utils.check_file_exists(args.preprocessed) else True

    def get_search_engine(self) -> dict[str, list[str]]:
        """
        Function creates a search engine that matches k sequences to the sentences they occur in

        Dictionaries in python use hash tables behind the scenes making lookup O(1) and
        that's why I picked a dictionary to represent the search engine
        Returns:
            dict[str, list[str]]: A dictionary that maps k sequences to sentences
        """

        return {" ".join(key): [sentence for sentence in self.__sentences if all(
            Utils.check_contains(word, sentence) for word in key)] for key in self.__kseq_keys}

    def get_task_output(self) -> str:
        """
        Function gets the search engine and formats the output

        Returns:
            str: the output in JSON format
        """

        self.__search_engine = self.get_search_engine()

        output = {
            f"Question {self.__question_num}": {
                f"K-Seq Matches": [[key, [sentence.split() for sentence in sentences]] for key,
                                   sentences in self.__search_engine.items() if sentences]
            }
        }

        return json.dumps(output, indent=4)
