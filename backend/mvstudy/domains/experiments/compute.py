"""一次运行一个已登记的算子。标准输入为一行 JSON 和图片，标准输出仅含 PNG。"""

import json
import sys
from contextlib import redirect_stdout
from io import BytesIO

from .operator import ENTRYPOINTS


def main() -> None:
    options = json.loads(sys.stdin.buffer.readline())
    source = BytesIO(sys.stdin.buffer.read())
    output = BytesIO()
    with redirect_stdout(sys.stderr):
        entry = options["entry"]
        operator = ENTRYPOINTS.get(entry)
        if operator is None:
            from .course_operators import ENTRYPOINTS as course
            operator = course[entry]
        operator(source, options["params"], output)
    sys.stdout.buffer.write(output.getvalue())


if __name__ == "__main__":
    main()
