import csv
import json
import re
import os.path
from argparse import Namespace


class Utils:
    LIST = 'l'
    SET = 's'
    DICT = 'd'

    SENTENCES = 's'
    NAMES = 'n'
    PAIRS = 'p'

    csv_data_options = dict[str, list[str]] | set[str] | list[str]
    json_data_options = list[str] | dict[str,
                                         list[str]] | list[tuple[str, str]]

    @staticmethod
    def csv_to_data_type(file_path: str, data_type: str) -> csv_data_options:
        """
        A function that turns a csv file to a list, set or dict
        if list or dict is chosen the file needs to have one column
        if a dict is chosen the file needs to have two columns

        Args:
            file_path (str): the path to the CSV file
            data_type (str): the data type. LIST for list, SET for set, DICT for dict

        Raises:
            ValueError: value error if a value other than LIST, SET or DICT are entered

        Returns:
            data_options: list, set or dict according to the input flag
        """

        with open(file_path, 'r') as file:
            reader = csv.reader(file)
            next(reader)

            if data_type == Utils.LIST:
                return [row[0] for row in reader if row]
            elif data_type == Utils.SET:
                return {row[0] for row in reader if row}
            elif data_type == Utils.DICT:
                return {row[0]: row[1].split(",") if row[1] else [] for row in reader if row}
            else:
                raise ValueError("invalid input")

    @staticmethod
    def read_single_key_to_data(json_file_path: str, keys: list[str]) -> list[list[str]]:
        """Function reads a json with one key to a list of lists of strings
           it's used for k sequences and for direct connections, tasks: 4, 7, 8
        """
        with open(json_file_path, "r") as file:
            return sorted(json.load(file)[keys[0]])

    @staticmethod
    def read_preprocessed_json(processed_data_path: str, data_type: str) -> json_data_options:
        """
        A function that turns a csv file to a list of strings (in two formats) or a list of tuples

        Args:
            processed_data_path (str): the path to read from
            data_type (str): the data type desired by the user

        Raises:
            ValueError: value error if a value other than SENTENCES, NAMES or PAIRS is entered

        Returns:
            json_data_options: the JSON file input in a manageable data type
        """

        with open(processed_data_path, "r") as file:
            processed_data = json.load(file)

            if data_type == Utils.SENTENCES:
                return [" ".join(sentence) for sentence in processed_data['Question 1']['Processed Sentences']]

            elif data_type == Utils.NAMES:
                return {" ".join(name[0]): [" ".join(value) for value in name[1]] for
                        name in processed_data['Question 1']["Processed Names"]}

            elif data_type == Utils.PAIRS:
                return [(" ".join(pair[0]), " ".join(pair[1])) for
                        pair in processed_data['Question 6']['Pair Matches']]
            else:
                raise ValueError("invalid input")

    @staticmethod
    def check_contains(word: str, string: str) -> re.Match[str] | None:
        """Function checks if the string contains the word"""
        return re.search(rf'\b{re.escape(word)}\b', string)

    @staticmethod
    def check_file_exists(file_name: str) -> bool:
        """Function checks if the file exists"""
        return isinstance(file_name, str) and os.path.isfile(file_name)

    @staticmethod
    def check_valid_task_num(task_num: str) -> bool:
        """Function checks if the task number is valid"""
        return isinstance(task_num, str) and task_num.isdigit() and 1 <= int(task_num) <= 9

    @staticmethod
    def check_positive(num: int) -> bool:
        """Function checks if the number is positive"""
        return isinstance(num, int) and 1 <= num

    @staticmethod
    def check_none_negative(num: int) -> bool:
        """Function checks if the number is non negative"""
        return isinstance(num, int) and 0 <= num
