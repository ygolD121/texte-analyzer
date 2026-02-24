#!/usr/bin/env python3
from typing import Sequence
from text_analyzer import *
from argparse import Namespace
import argparse
import time
start = time.time()


# add text analyzer class that gets different varibles according to the nodes


def readargs(args: Sequence[str] | None = None) -> Namespace:
    """
    function reads arguments from the command line

    Args:
        args (Namespace, None): a Namespace object. Defaults to None.

    Returns:
        Namespace: a Namespace object that parsers command line arguments to accessible attributes
    """

    parser = argparse.ArgumentParser(
        prog='Text Analyzer project',
    )
    # General arguments
    parser.add_argument('-t', '--task',
                        help="task number",
                        required=True
                        )
    parser.add_argument('-s', '--sentences',
                        help="Sentence file path",
                        )
    parser.add_argument('-n', '--names',
                        help="Names file path",
                        )
    parser.add_argument('-r', '--removewords',
                        help="Words to remove file path",
                        )
    parser.add_argument('-p', '--preprocessed',
                        help="json with preprocessed data",
                        )
    # Task specific arguments
    parser.add_argument('--maxk',
                        type=int,
                        help="Max k",
                        )
    parser.add_argument('--fixed_length',
                        type=int,
                        help="fixed length to find",
                        )
    parser.add_argument('--windowsize',
                        type=int,
                        help="Window size",
                        )
    parser.add_argument('--pairs',
                        help="json file with list of pairs",
                        )
    parser.add_argument('--threshold',
                        type=int,
                        help="graph connection threshold",
                        )
    parser.add_argument('--maximal_distance',
                        type=int,
                        help="maximal distance between nodes in graph",
                        )

    parser.add_argument('--qsek_query_path',
                        help="json file with query path",
                        )
    return parser.parse_args(args)


def main() -> None:
    try:
        Text_Analyzer(readargs()).analyze_text()
    except Exception as e:
        print("invalid input")


if __name__ == "__main__":
    main()
