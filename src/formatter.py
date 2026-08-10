# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import re
from typing import List

class CodeFormatter:
    """SpeedFly Source Code Formatter (sf fmt)."""

    @staticmethod
    def format_code(source: str) -> str:
        lines = source.splitlines()
        formatted_lines: List[str] = []
        indent_level = 0
        indent_str = "    "

        for raw_line in lines:
            line = raw_line.strip()
            if not line:
                if formatted_lines and formatted_lines[-1] != "":
                    formatted_lines.append("")
                continue

            # Check if line closes braces at start
            closing_count = 0
            for ch in line:
                if ch in ('}', ']'):
                    closing_count += 1
                elif ch in (' ', '\t'):
                    continue
                else:
                    break

            current_indent = max(0, indent_level - closing_count)
            formatted_line = (indent_str * current_indent) + line
            formatted_lines.append(formatted_line)

            # Update indent level based on net braces
            open_braces = line.count('{') + line.count('[')
            close_braces = line.count('}') + line.count(']')
            indent_level += (open_braces - close_braces)
            if indent_level < 0:
                indent_level = 0

        result = "\n".join(formatted_lines).strip() + "\n"
        return result
