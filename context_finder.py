from collections import defaultdict
from argparse import Namespace
from sequence_counter import *
from basic_search_engine import *
from utils import *
import json


class ContextFinder:
    """
    This class identifies all k-length sequences that occur with each person in the same sentence.
    """

    def __init__(self, sentences: list[str], people: dict[str, list[str]], task_num: int, maxk: int) -> None:
        """
        a constructor for the context finder class

        Args:
            sentences (list[str]): a list of sentences
            people (dict[str, list[str]]): a dict that maps names to other names
            task_num (int): the number of the task
            maxk (int): the maximal length of k sequences
        """

        self.__sentence_to_words: dict[str, list[str]] = {
            sentence: (sentence.split()) for sentence in sentences}

        self.__people_dict: dict[str, list[str]] = people

        self.__maxk = maxk

        self.__context_finder: dict[str, set[str]] = defaultdict(set)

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

        return Utils.check_positive(args.maxk) and (Utils.check_file_exists(args.names)
                                                    if not Utils.check_file_exists(args.preprocessed) else True)

    def get_context(self) -> dict[str, set[str]]:
        """
        function gets all k length sequences for each sentence and checks
        if the person occurs in the same sentence as them

        Returns:
            dict[str, list[str]]: a dictionary matching people to lists of k sequences
        """
        people_to_kseq = defaultdict(set)
        for sentence in self.__sentence_to_words:
            kseqs = set()

            for k in range(1, self.__maxk + 1):
                for i in range(len(sentence) - k):
                    kseq = " ".join(
                        self.__sentence_to_words[sentence][i:i + k])
                    if kseq:
                        kseqs.add(kseq)

            people_in_sentence = set()
            for person in self.__people_dict:
                all_names = [person] + person.split() + \
                    self.__people_dict[person]
                if any(Utils.check_contains(name, sentence) for
                       name in all_names):
                    people_in_sentence.add(person)

            for person in people_in_sentence:
                people_to_kseq[person].update(kseqs)

        return people_to_kseq

    def get_task_output(self) -> str:
        """
        Function gets the k sequences that appear in the same sentence as 
        the different people and formats the output

        Returns:
            str: the output in JSON format
        """

        self.__context_finder = self.get_context()

        output = {
            f"Question {self.__task_num}": {
                f"Person Contexts and K-Seqs": sorted([[person, sorted([kseq.split() for kseq in list_of_kseq_for_person])]
                                                       for person, list_of_kseq_for_person in self.__context_finder.items()])
            }
        }

        return json.dumps(output, indent=4)
