"""Read independent text files concurrently, preserving argument order."""
import asyncio
import sys
from pathlib import Path

import aiofiles


async def inspect_file(path: Path) -> tuple[str, int]:
    async with aiofiles.open(path, encoding="utf-8") as stream:
        content = await stream.read()
    return path.name, len(content.splitlines())


async def main(paths: list[Path]) -> None:
    results = await asyncio.gather(*(inspect_file(p) for p in paths))
    for name, lines in results:
        print(f"{name}: {lines} lines")


if __name__ == "__main__":
    inputs = [Path(arg) for arg in sys.argv[1:]] or sorted(Path(__file__).parent.glob("*.py"))
    asyncio.run(main(inputs))
