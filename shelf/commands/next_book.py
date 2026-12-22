"""shelf next"""

from __future__ import annotations

import argparse

from shelf.recommend import print_recommendations
from shelf.store import Store


def register(subparsers) -> None:
    parser = subparsers.add_parser("next", help="recommend up to two unread books")
    parser.set_defaults(handler=run)


def run(args: argparse.Namespace, store: Store) -> int:
    print_recommendations(store.load())
    return 0
