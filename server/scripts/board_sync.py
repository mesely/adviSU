"""Move the sprint board between the live database and Git.

    python server/scripts/board_sync.py export            # database -> data/project/board.json
    python server/scripts/board_sync.py import --yes      # data/project/board.json -> database

`import` replaces the live board, so it asks for `--yes`. Commit the exported file to share the
board with someone who runs a separate database, and with coding agents that only read the repo.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from modules import project_board  # noqa: E402


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("direction", choices=["export", "import"])
    parser.add_argument("--yes", action="store_true", help="confirm replacing the live board on import")
    args = parser.parse_args()

    path = project_board.SEED_PATH
    if args.direction == "export":
        board = await project_board.load()
        if not board["tasks"] and not board["sprints"]:
            raise SystemExit("The live board is empty; nothing exported.")
        path.write_text(json.dumps(board, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    else:
        if not args.yes:
            raise SystemExit("This replaces every sprint and task in the database. Add --yes to continue.")
        board = json.loads(path.read_text(encoding="utf-8"))
        await project_board.replace_all(board)
    print(f"{args.direction}ed {len(board['sprints'])} sprints and {len(board['tasks'])} tasks ({path})")


if __name__ == "__main__":
    asyncio.run(main())
