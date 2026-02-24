from utils import Utils
from preprocessor import Preprocessor
from sequence_counter import SequenceCounter
from people_mentioned_counter import PeopleMentionedCounter
from basic_search_engine import BasicSearchEngine
from context_finder import ContextFinder
from direct_connections import DirectConnections
from indirect_connections import IndirectConnections
from fixed_indirect_connections import FixedIndirectConnections
from group_sentences import GroupSentences
from argparse import Namespace
from typing import Callable, cast, Any
from enum import Enum


class Task(Enum):
    PREPROCESSOR = "1"
    SEQUENCE_COUNTER = "2"
    PEOPLE_MENTIONED_COUNTER = "3"
    BASIC_SEARCH_ENGINE = "4"
    CONTEXT_FINDER = "5"
    DIRECT_CONNECTIONS = "6"
    INDIRECT_CONNECTIONS = "7"
    FIXED_INDIRECT_CONNECTIONS = "8"
    GROUP_SENTENCES = "9"


class Text_Analyzer:
    """
    Class performs all the tasks according to the input given through command line
    the task is in charge of making sure the input is valid and redirecting the input
    to the necessary task 
    """

    def __init__(self, args: Namespace):
        """
        A constructor for the text analyzer class

        Args:
            args (Namespace): the command line inputs
        """

        self.__args: Namespace = args
        self.__sentences: list[str] = []
        self.__bad_words: set[str] = set()
        self.__people: dict[str, list[str]] = {}
        self.__direct_connections: list[tuple[str, str]] = []

    def all_tasks(self, task: str) -> dict[str, Any]:
        """
        This function returns the class constructors as a function
        it is used for using the functions' check_task_requirements method 

        Returns:
            dict[str, Any]: all the class constructors
        """

        tasks: dict[str, Any] = {
            Task.PREPROCESSOR.value: Preprocessor,
            Task.SEQUENCE_COUNTER.value: SequenceCounter,
            Task.PEOPLE_MENTIONED_COUNTER.value: PeopleMentionedCounter,
            Task.BASIC_SEARCH_ENGINE.value: BasicSearchEngine,
            Task.CONTEXT_FINDER.value: ContextFinder,
            Task.DIRECT_CONNECTIONS.value: DirectConnections,
            Task.INDIRECT_CONNECTIONS.value: IndirectConnections,
            Task.FIXED_INDIRECT_CONNECTIONS.value: FixedIndirectConnections,
            Task.GROUP_SENTENCES.value: GroupSentences
        }

        return tasks

    def get_task_instance(self, task: str) -> dict[str, Callable[[], Any]]:
        """
        This function returns a task according to input

        Returns:
            dict[str, Callable[[], Any]]: _description_
        """

        task_data = (self.__sentences, self.__people, self.__args.task)

        tasks: dict[str, Callable[[], Any]] = {
            Task.PREPROCESSOR.value: lambda: Preprocessor(*task_data, self.__bad_words),

            Task.SEQUENCE_COUNTER.value: lambda: SequenceCounter(
                self.__sentences,
                self.__args.task,
                self.__args.maxk
            ),

            Task.PEOPLE_MENTIONED_COUNTER.value: lambda: PeopleMentionedCounter(*task_data),

            Task.BASIC_SEARCH_ENGINE.value: lambda: BasicSearchEngine(
                self.__sentences,
                self.__args.task,
                Utils.read_single_key_to_data(
                    self.__args.qsek_query_path, ["keys"])
            ),

            Task.CONTEXT_FINDER.value: lambda: ContextFinder(*task_data, self.__args.maxk),

            Task.DIRECT_CONNECTIONS.value: lambda: DirectConnections(
                *task_data,
                self.__args.windowsize,
                self.__args.threshold
            ),

            Task.INDIRECT_CONNECTIONS.value: lambda: IndirectConnections(
                *task_data,
                self.__args.windowsize,
                self.__args.threshold,
                self.__args.maximal_distance,
                Utils.read_single_key_to_data(self.__args.pairs, ["keys"]),
                self.__direct_connections
            ),

            Task.FIXED_INDIRECT_CONNECTIONS.value: lambda: FixedIndirectConnections(
                *task_data,
                self.__args.windowsize,
                self.__args.threshold,
                Utils.read_single_key_to_data(self.__args.pairs, ["keys"]),
                self.__direct_connections,
                self.__args.fixed_length
            ),

            Task.GROUP_SENTENCES.value: lambda: GroupSentences(
                self.__sentences,
                self.__args.task,
                self.__args.threshold
            )
        }

        return tasks

    def get_data_from_csv(self) -> None:
        """
        Function gets the data from the csv files
        """

        self.__sentences = cast(list[str], Utils.csv_to_data_type(
            self.__args.sentences, Utils.LIST) if self.__args.sentences else None)

        self.__bad_words = cast(set[str], Utils.csv_to_data_type(
            self.__args.removewords, Utils.SET) if self.__args.removewords else None)

        self.__people = cast(dict[str, list[str]], Utils.csv_to_data_type(
            self.__args.names, Utils.DICT) if self.__args.names else None)

    def process_information(self) -> None:
        """
        Function gives values to the private fields according to the command line inputs
        """

        if not self.__args.task == Task.PREPROCESSOR.value and not self.__args.preprocessed:
            if self.__sentences:
                self.__sentences = Preprocessor.preprocess_sentences(
                    self.__sentences, self.__bad_words)
            if self.__people:
                self.__people = Preprocessor.preprocess_people(
                    self.__people, self.__bad_words)

        elif self.__args.preprocessed:
            processed_data_path = self.__args.preprocessed

            if self.__args.task != Task.INDIRECT_CONNECTIONS.value and self.__args.task != Task.FIXED_INDIRECT_CONNECTIONS.value:

                self.__sentences = cast(list[str], Utils.read_preprocessed_json(
                    processed_data_path, Utils.SENTENCES))

                self.__people = cast(dict[str, list[str]], Utils.read_preprocessed_json(
                    processed_data_path, Utils.NAMES))

            else:
                self.__direct_connections = cast(list[tuple[str, str]],
                                                 Utils.read_preprocessed_json(processed_data_path, Utils.PAIRS))

    def check_valid_input(self) -> bool:
        """
        Function is in charge of checking if the input from the command line is valid

        Returns:
            bool: if the input is valid or not
        """

        if not Utils.check_valid_task_num(self.__args.task):
            return False

        if not self.__args.preprocessed and not (
                Utils.check_file_exists(self.__args.sentences) and
                Utils.check_file_exists(self.__args.removewords)):
            return False

        elif self.__args.preprocessed and not Utils.check_file_exists(self.__args.preprocessed):
            return False

        task = self.all_tasks(self.__args.task)

        if not task[self.__args.task].check_task_requirements(self.__args):
            return False

        return True

    def analyze_text(self) -> bool:
        """
        Function performs the task according to the command line input
        """

        if not self.check_valid_input():
            raise ValueError("invalid input")

        self.get_data_from_csv()
        self.process_information()

        task = self.get_task_instance(self.__args.task)

        print(task[self.__args.task]().get_task_output(), end="")

        return True
