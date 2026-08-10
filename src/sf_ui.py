# SpeedFly Programming Language
# Created by kangpcode (Dhafa Nazula Permadi). All rights reserved.

import html
from typing import Dict, List, Any, Optional, Callable

class SFElementNode:
    """SpeedFly Element virtual node."""
    def __init__(self, element_type: str, props: Optional[Dict[str, Any]] = None, children: Optional[List[Any]] = None):
        self.element_type = element_type
        self.props: Dict[str, Any] = props or {}
        self.children: List[Any] = children or []
        self.styles: Dict[str, str] = {}

    def bold(self) -> 'SFElementNode':
        self.styles['font-weight'] = 'bold'
        return self

    def italic(self) -> 'SFElementNode':
        self.styles['font-style'] = 'italic'
        return self

    def muted(self) -> 'SFElementNode':
        self.styles['color'] = '#94a3b8'
        return self

    def color(self, color_hex: str) -> 'SFElementNode':
        self.styles['color'] = color_hex
        return self

    def size(self, pt: int) -> 'SFElementNode':
        self.styles['font-size'] = f"{pt}px"
        return self

    def __repr__(self) -> str:
        return f"Element<{self.element_type} props={self.props} children={len(self.children)}>"

# Helper element factory functions
def Text(content: str) -> SFElementNode:
    return SFElementNode("Text", {"content": content})

def Button(label: str, onClick: Optional[Callable] = None) -> SFElementNode:
    return SFElementNode("Button", {"label": label, "onClick": onClick})

def Column(children: Optional[List[Any]] = None, **props) -> SFElementNode:
    return SFElementNode("Column", props, children or [])

def Row(children: Optional[List[Any]] = None, **props) -> SFElementNode:
    return SFElementNode("Row", props, children or [])

def Box(children: Optional[List[Any]] = None, **props) -> SFElementNode:
    return SFElementNode("Box", props, children or [])

class SFDiff:
    """Virtual Element Tree Reconciliation."""
    @staticmethod
    def diff(old_tree: Optional[SFElementNode], new_tree: Optional[SFElementNode]) -> List[str]:
        patches = []
        if old_tree is None and new_tree is not None:
            patches.append(f"CREATE_NODE: {new_tree.element_type}")
        elif old_tree is not None and new_tree is None:
            patches.append(f"DELETE_NODE: {old_tree.element_type}")
        elif old_tree is not None and new_tree is not None:
            if old_tree.element_type != new_tree.element_type:
                patches.append(f"REPLACE_NODE: {old_tree.element_type} -> {new_tree.element_type}")
            else:
                if old_tree.props != new_tree.props:
                    patches.append(f"UPDATE_PROPS: {new_tree.element_type}")
        return patches

class TerminalRenderer:
    """ANSI Styled Terminal UI Renderer for SpeedFly."""
    @staticmethod
    def render(node: Any, indent: int = 0) -> str:
        prefix = "  " * indent
        if isinstance(node, SFElementNode):
            el_type = node.element_type.upper()
            if el_type == "TEXT":
                txt = node.props.get("content", "")
                style = "\033[1m" if "bold" in node.styles.get("font-weight", "") else ""
                reset = "\033[0m"
                return f"{prefix}📄 {style}{txt}{reset}\n"
            elif el_type == "BUTTON":
                lbl = node.props.get("label", "Button")
                return f"{prefix}🔘 [\033[36m {lbl} \033[0m]\n"
            elif el_type in ("COLUMN", "ROW", "BOX"):
                box_char = "📦" if el_type == "BOX" else ("📑" if el_type == "COLUMN" else "📊")
                out = f"{prefix}{box_char} <{node.element_type}>\n"
                for child in node.children:
                    out += TerminalRenderer.render(child, indent + 1)
                return out
            else:
                out = f"{prefix}🔹 <{node.element_type}>\n"
                for child in node.children:
                    out += TerminalRenderer.render(child, indent + 1)
                return out
        return f"{prefix}{str(node)}\n"

class WebRenderer:
    """Interactive Modern Web UI Renderer with glassmorphism design."""
    @staticmethod
    def render_to_html(root_node: SFElementNode, title: str = "SpeedFly App") -> str:
        body_content = WebRenderer._node_to_html(root_node)
        return f"""<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{html.escape(title)} — SpeedFly UI</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
    <style>
        :root {{
            --bg-gradient: linear-gradient(135deg, #090d16 0%, #0f172a 50%, #1e1b4b 100%);
            --glass-bg: rgba(30, 41, 59, 0.7);
            --glass-border: rgba(255, 255, 255, 0.12);
            --primary: #38bdf8;
            --primary-glow: rgba(56, 189, 248, 0.35);
            --accent: #818cf8;
            --text: #f8fafc;
            --text-muted: #94a3b8;
        }}
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        body {{
            font-family: 'Outfit', -apple-system, BlinkMacSystemFont, sans-serif;
            background: var(--bg-gradient);
            color: var(--text);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 24px;
        }}
        .sf-container {{
            background: var(--glass-bg);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            border: 1px solid var(--glass-border);
            border-radius: 24px;
            padding: 40px;
            box-shadow: 0 20px 50px rgba(0, 0, 0, 0.5), 0 0 30px var(--primary-glow);
            max-width: 600px;
            width: 100%;
            display: flex;
            flex-direction: column;
            gap: 20px;
            animation: fadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1);
        }}
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(20px) scale(0.98); }}
            to {{ opacity: 1; transform: translateY(0) scale(1); }}
        }}
        .sf-header {{
            display: flex;
            align-items: center;
            gap: 12px;
            border-bottom: 1px solid var(--glass-border);
            padding-bottom: 16px;
        }}
        .sf-badge {{
            background: linear-gradient(135deg, #0284c7, #6366f1);
            color: white;
            font-size: 11px;
            font-weight: 700;
            padding: 4px 10px;
            border-radius: 20px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        .sf-title {{
            font-size: 20px;
            font-weight: 700;
            background: linear-gradient(90deg, #38bdf8, #818cf8);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }}
        .sf-column {{
            display: flex;
            flex-direction: column;
            gap: 16px;
            align-items: center;
        }}
        .sf-row {{
            display: flex;
            flex-direction: row;
            gap: 12px;
            justify-content: center;
            align-items: center;
            flex-wrap: wrap;
        }}
        .sf-box {{
            background: rgba(15, 23, 42, 0.6);
            border: 1px solid var(--glass-border);
            border-radius: 16px;
            padding: 20px;
            width: 100%;
        }}
        .sf-text {{
            font-size: 16px;
            line-height: 1.6;
        }}
        .sf-button {{
            background: linear-gradient(135deg, #0284c7, #6366f1);
            color: white;
            border: none;
            border-radius: 12px;
            padding: 12px 24px;
            font-family: inherit;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.2s ease;
            box-shadow: 0 4px 14px rgba(2, 132, 199, 0.4);
        }}
        .sf-button:hover {{
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(2, 132, 199, 0.6);
        }}
        .sf-footer {{
            margin-top: 16px;
            text-align: center;
            font-size: 12px;
            color: var(--text-muted);
            border-top: 1px solid var(--glass-border);
            padding-top: 16px;
        }}
    </style>
</head>
<body>
    <div class="sf-container">
        <div class="sf-header">
            <span class="sf-badge">SpeedFly UI</span>
            <span class="sf-title">SpeedFly™ Reactive App</span>
        </div>
        <div class="sf-body">
            {body_content}
        </div>
        <div class="sf-footer">
            SpeedFly Language & UI Framework — Created by kangpcode (Dhafa Nazula Permadi).
        </div>
    </div>
</body>
</html>"""

    @staticmethod
    def _node_to_html(node: Any) -> str:
        if isinstance(node, SFElementNode):
            el = node.element_type.lower()
            style_str = "; ".join(f"{k}: {v}" for k, v in node.styles.items())
            style_attr = f' style="{style_str}"' if style_str else ""

            if el == "text":
                content = html.escape(str(node.props.get("content", "")))
                return f'<div class="sf-text"{style_attr}>{content}</div>'
            elif el == "button":
                label = html.escape(str(node.props.get("label", "Button")))
                return f'<button class="sf-button"{style_attr}>{label}</button>'
            elif el == "column":
                children_html = "".join(WebRenderer._node_to_html(c) for c in node.children)
                return f'<div class="sf-column"{style_attr}>{children_html}</div>'
            elif el == "row":
                children_html = "".join(WebRenderer._node_to_html(c) for c in node.children)
                return f'<div class="sf-row"{style_attr}>{children_html}</div>'
            elif el == "box":
                children_html = "".join(WebRenderer._node_to_html(c) for c in node.children)
                return f'<div class="sf-box"{style_attr}>{children_html}</div>'
            else:
                children_html = "".join(WebRenderer._node_to_html(c) for c in node.children)
                return f'<div class="sf-custom sf-{el}"{style_attr}>{children_html}</div>'
        return f'<div class="sf-text">{html.escape(str(node))}</div>'
