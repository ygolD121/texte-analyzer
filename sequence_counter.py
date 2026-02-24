import json
from collections import defaultdict
from argparse import Namespace
from typing import Any
from utils import *


class SequenceCounter:
    """
    This class counts how many times a sequence of length 1 - k occurs in the data
    """

    def __init__(self, sentences: list[str], task_num: int, maxk: int) -> None:
        """
        A constructor for the sequence counter class

        Args:
            sentences (list[str]): a list of sentences
            task_num (int): the number of the task
            maxk (int): the maximal length for the k sequences
        """

        self.__sentences: list[list[str]] = [
            sentence.split() for sentence in sentences]

        self.__maxk: int = maxk

        self.__sequence_dict: dict[str, int] = defaultdict(int)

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

        return Utils.check_positive(args.maxk) if not Utils.check_file_exists(args.preprocessed) else True

    def get_word_count(self) -> dict[str, int]:
        """
        Function counts the occurrence of a sequence in the data

        Returns:
            dict[str, int]: a dictionary mapping every k sequence to its occurrence
        """

        sequence_dict: dict[str, int] = defaultdict(int)
        for words in self.__sentences:
            for k_seq in range(1, self.__maxk + 1):
                for i in range(len(words) - k_seq + 1):
                    sequence_dict[" ".join(words[i:i + k_seq])] += 1

        return sequence_dict

    def __format_output(self) -> list[Any]:
        """
        Function turns the list of words into the output format
        used any in the typing as the type was too complex and not that relevant

        Returns:
            list[any]: A list in the needed format
        """

        seq_counts:  list[Any] = []

        for count in range(1, self.__maxk + 1):
            curr_seq: list[Any] = []
            curr_seq.append(f"{count}_seq")
            curr_count: list[Any] = []

            for key, value in sorted(self.__sequence_dict.items(), key=lambda item: item[0]):
                if len(key.split()) == count:
                    curr_count.append([key, value])
            curr_seq.append(curr_count)
            seq_counts.append(curr_seq)

        return seq_counts

    def get_task_output(self) -> str:
        """
        Function puts the occurrences of words into the a specific JSON format

        Returns:
            string: the formatted word count in JSON format
        """

        self.__sequence_dict = self.get_word_count()

        output = {
            f"Question {self.__task_num}": {
                f"{self.__maxk}-Seq Counts": self.__format_output()
            }
        }

        return json.dumps(output, indent=4)
