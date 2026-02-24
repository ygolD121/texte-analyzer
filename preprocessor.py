import string
from utils import *
import json
from argparse import Namespace


class Preprocessor:
    """
    This class takes the given raw text and modifies it to remove
    redundant words and simplifies the text.
    """

    def __init__(self, sentences: list[str], people: dict[str, list[str]], task_num: int,  bad_words: set[str]) -> None:
        """
        A constructor to the Preprocessor class

        Args:
            sentences(list[str]): a list of sentences
            people(dict[str, list[str]]): a dict that maps names to other names
            task_num(int): the number of the task
            bad_words(set[str]): a set of words to remove
        """

        self.__sentences_list = sentences

        self.__people_dict = people

        self.__bad_words_set = bad_words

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

        return Utils.check_file_exists(args.names)

    @staticmethod
    def __perform_transformation(sequence: str, bad_words: set[str]) -> str:
        """
        This function applies all the preprocessing operations to a single string

        Args:
            sequence (str): a string to apply the preprocessing operations on
            bad_words (set[str]): a set of words to remove

        Returns:
            str: the processed sentence
        """
        sequence = sequence.lower().translate(str.maketrans(
            string.punctuation, ' ' * len(string.punctuation)))

        return " ".join(word for word in sequence.split() if word not in bad_words)

    @staticmethod
    def preprocess_sentences(sentences: list[str], bad_words: set[str]) -> list[str]:
        """
        This function applies all the preprocessing operations to the sentences

        Args:
            sentences (list[str]): a list of sentences
            bad_words (set[str]): a set of bad words

        Returns:
            list[str]: the processed sentences
        """

        return [transformed_sentence for sentence in sentences if (
            transformed_sentence := Preprocessor.__perform_transformation(sentence, bad_words))]

    @staticmethod
    def preprocess_people(people: dict[str, list[str]], bad_words: set[str]) -> dict[str, list[str]]:
        """
        This function applies all the preprocessing operations to the people

        Args:
            people (dict[str, list[str]]): a dictionary linking people names to nicknames
            bad_words (set[str]): a set of words to remove

        Returns:
            dict[str, list[str]]: the processed people
        """

        processed_dict: dict[str, list[str]] = {}
        for name, other_names in people.items():
            name = Preprocessor.__perform_transformation(name, bad_words)

            if name and name not in processed_dict:
                processed_dict[name] = [Preprocessor.__perform_transformation(
                    other_name, bad_words) for other_name in other_names if other_name not in name]

        return processed_dict

    def get_task_output(self) -> str:
        """
        This function performs the preprocessing operations on the
        class inputs and returns the processed data

        Returns:
            str: the processed data in JSON format
        """

        self.__sentences_list = self.preprocess_sentences(
            self.__sentences_list, self.__bad_words_set)
        self.__people_dict = self.preprocess_people(
            self.__people_dict, self.__bad_words_set)

        formatted_sentences: list[list[str]] = [sentence.split()
                                                for sentence in self.__sentences_list]

        formatted_names: list[list[object]] = [[key.split(), [value.split() for value in values if value]]
                                               for key, values in self.__people_dict.items()]

        output = {
            f"Question {self.__task_num}": {
                "Processed Sentences": formatted_sentences,
                "Processed Names": formatted_names
            }
        }

        return json.dumps(output, indent=4)
