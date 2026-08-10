# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

from typing import List
from src.ast_nodes import Program, ClassDecl, FunctionDecl, UIDecl, ComponentDecl

class DocGenerator:
    """SpeedFly API Documentation Generator (sf doc)."""

    @staticmethod
    def generate_markdown(program: Program, filename: str = "main.sf") -> str:
        lines: List[str] = []
        lines.append(f"# Documentation for `{filename}`")
        lines.append("")
        lines.append("**SpeedFly Language — Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.**")
        lines.append("")

        if program.package:
            lines.append(f"**Package:** `{program.package.name}`")
            lines.append("")

        if program.imports:
            lines.append("## Imports")
            for imp in program.imports:
                alias = f" as {imp.alias}" if imp.alias else ""
                lines.append(f"- `import \"{imp.path}\"{alias}`")
            lines.append("")

        # Classes
        classes = [d for d in program.declarations if isinstance(d, ClassDecl)]
        if classes:
            lines.append("## Classes")
            for cls in classes:
                inheritance = f" extends `{cls.parent}`" if cls.parent else ""
                lines.append(f"### `class {cls.name}`{inheritance}")
                lines.append("")
                if cls.fields:
                    lines.append("#### Fields")
                    for f in cls.fields:
                        kind = "let" if f.is_let else "var"
                        t = f": {f.type_annotation}" if f.type_annotation else ""
                        lines.append(f"- `{kind} {f.name}{t}`")
                    lines.append("")

                if cls.constructor:
                    lines.append("#### Constructor")
                    params_str = ", ".join(f"{p.name}: {p.type_annotation or 'Any'}" for p in cls.constructor.params)
                    lines.append(f"- `func new({params_str}) -> {cls.name}`")
                    lines.append("")

                if cls.methods:
                    lines.append("#### Methods")
                    for m in cls.methods:
                        params_str = ", ".join(f"{p.name}: {p.type_annotation or 'Any'}" for p in m.params)
                        ret = f" -> {m.return_type}" if m.return_type else ""
                        lines.append(f"- `func {m.name}({params_str}){ret}`")
                    lines.append("")

        # Functions
        functions = [d for d in program.declarations if isinstance(d, FunctionDecl)]
        if functions:
            lines.append("## Functions")
            for fn in functions:
                params_str = ", ".join(f"{p.name}: {p.type_annotation or 'Any'}" for p in fn.params)
                ret = f" -> {fn.return_type}" if fn.return_type else ""
                lines.append(f"### `func {fn.name}({params_str}){ret}`")
                lines.append("")

        # UI & Components
        uis = [d for d in program.declarations if isinstance(d, (UIDecl, ComponentDecl))]
        if uis:
            lines.append("## UI & Components")
            for u in uis:
                tag = "component" if isinstance(u, ComponentDecl) else "ui"
                lines.append(f"### `{tag} {u.name}`")
                lines.append("")

        lines.append("---")
        lines.append("*Generated automatically by SpeedFly DocGen (`sf doc`)*")
        return "\n".join(lines) + "\n"
