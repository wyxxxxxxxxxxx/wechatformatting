#!/usr/bin/env python3
"""
微信公众号简洁排版工具
将 Markdown 转换为微信公众号优化的 HTML 格式
"""

import re
import sys
import os
from pathlib import Path
from typing import Tuple

if sys.platform == 'win32':
    os.environ['PYTHONIOENCODING'] = 'utf-8'

THEME_COLOR = "#2563eb"
TEXT_COLOR = "#1f2937"
TEXT_LIGHT = "#6b7280"
BORDER_COLOR = "#e5e7eb"
BG_QUOTE = "#f9fafb"

def escape_html(text: str) -> str:
    replacements = [
        ("&", "&amp;"),
        ("<", "&lt;"),
        (">", "&gt;"),
    ]
    for old, new in replacements:
        text = text.replace(old, new)
    return text

def parse_frontmatter(lines: list) -> Tuple[list, str]:
    if len(lines) < 3 or lines[0] != "---":
        return [], "\n".join(lines)
    for i in range(1, len(lines)):
        if lines[i] == "---":
            frontmatter = lines[1:i]
            content = "\n".join(lines[i+1:])
            return frontmatter, content
    return [], "\n".join(lines)

def generate_h1(title: str) -> str:
    return f'''<div style="text-align: center; margin: 32px 0 28px;"><h1 style="margin: 0 0 14px; font-size: 26px; font-weight: 800; color: #0f172a; letter-spacing: 1.5px; line-height: 1.4;">{title}</h1><div style="width: 80px; height: 4px; background: linear-gradient(to right, #1e40af, #3b82f6); margin: 0 auto; border-radius: 2px;"></div></div>'''

def generate_h2(title: str) -> str:
    return f'''<div style="margin: 36px 0 20px; text-align: center;"><span style="font-size: 20px; font-weight: 700; color: #0f172a; margin: 0 10px; letter-spacing: 0.5px;">{title}</span></div>'''

def generate_h3(title: str) -> str:
    return f'''<h3 style="margin: 26px 0 14px; font-size: 17px; font-weight: 700; color: #0f172a; padding: 10px 16px; border-left: 4px solid #1e40af; background: linear-gradient(to right, #eff6ff, transparent); border-radius: 0 4px 4px 0;">{title}</h3>'''

def generate_comment_box(content: str) -> str:
    content = content.replace("**简评**：", "").strip()
    return f'''<div style="margin: 20px 0; padding: 16px 20px; background: #ecfdf5; border: 1px solid #a7f3d0; border-radius: 8px;"><div style="font-size: 14px; font-weight: 700; color: #059669; margin-bottom: 8px;">简评</div><div style="font-size: 15px; line-height: 1.8; color: #1f2937;">{content}</div></div>'''

def generate_source_box(url: str) -> str:
    url = url.replace("**来源**：", "").strip()
    return f'''<div style="margin: 28px 0 16px; padding: 14px 18px; background: #eff6ff; border-radius: 8px; border: 1px dashed #e2e8f0;"><p style="margin: 0; font-size: 13px; color: #64748b; line-height: 1.8; word-break: break-all;">来源：<a href="{url}" style="color: #1e40af; text-decoration: none; word-break: break-all;">{url}</a></p></div>'''

def generate_paragraph(content: str) -> str:
    return f'<p style="margin: 16px 0; font-size: 16px; line-height: 2; color: #1f2937;">{content}</p>'

def generate_list_item(content: str) -> str:
    content = content.lstrip("●").strip()
    return f'<div style="margin: 8px 0; padding-left: 24px; font-size: 16px; line-height: 1.9; color: #1f2937;"><span style="color: #1e40af; margin-left: -18px; margin-right: 8px; font-size: 8px; vertical-align: middle;">●</span>{content}</div>'

def generate_divider() -> str:
    return f'''<div style="text-align: center; margin: 30px 0; font-size: 8px; letter-spacing: 16px; color: #3b82f6; opacity: 0.6;">● ● ●</div>'''

def process_markdown(content: str) -> str:
    lines = content.strip().split("\n")
    html_lines = []
    
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        
        if not line:
            i += 1
            continue

        if line.startswith("### "):
            html_lines.append(generate_h3(escape_html(line[4:])))
        elif line.startswith("## "):
            html_lines.append(generate_h2(escape_html(line[3:])))
        elif line.startswith("# "):
            html_lines.append(generate_h1(escape_html(line[2:])))
        elif line.strip() in ["---", "***", "___"]:
            html_lines.append(generate_divider())
        elif line.startswith("●"):
            formatted = escape_html(line)
            formatted = re.sub(r'\*\*([^*]+)\*\*', r'<strong style="color: #2563eb; font-weight: 600;">\1</strong>', formatted)
            html_lines.append(generate_list_item(formatted))
        elif line.startswith("**简评**："):
            formatted = escape_html(line)
            formatted = re.sub(r'\*\*([^*]+)\*\*', r'\1', formatted)
            html_lines.append(generate_comment_box(formatted))
        elif line.startswith("**来源**："):
            html_lines.append(generate_source_box(escape_html(line)))
        elif line.startswith("**要点：**"):
            html_lines.append(generate_h3("要点："))
        else:
            formatted = escape_html(line)
            formatted = re.sub(r'\*\*([^*]+)\*\*', r'<strong style="color: #2563eb; font-weight: 600;">\1</strong>', formatted)
            html_lines.append(generate_paragraph(formatted))
        
        i += 1

    return "\n".join(html_lines)

def generate_html(body: str, title: str = "") -> str:
    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>{escape_html(title) if title else '微信公众号文章'}</title>
</head>
<body style="margin: 0; padding: 20px; background-color: #ffffff; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;">
    <div style="max-width: 100%; margin: 0 auto;">
        {body}
    </div>
</body>
</html>'''
    return html

def format_markdown(markdown_text: str) -> str:
    lines = markdown_text.split("\n")
    frontmatter, content = parse_frontmatter(lines)
    
    title = ""
    if frontmatter:
        for line in frontmatter:
            if line.startswith("title:"):
                title = line[6:].strip().strip('"').strip("'")
    
    body_html = process_markdown(content)
    return generate_html(body_html, title)

def save_html_file(html_content: str, output_path: str) -> None:
    dir_path = os.path.dirname(output_path)
    if dir_path:
        os.makedirs(dir_path, exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

def get_html_output_path(input_path: str) -> str:
    path = Path(input_path)
    return str(path.parent / f"{path.stem}.html")

if __name__ == "__main__":
    save_html = False
    input_path = None

    for arg in sys.argv[1:]:
        if arg == "--save-html":
            save_html = True
        elif arg.startswith("-"):
            continue
        else:
            input_path = arg

    if not input_path:
        markdown_input = sys.stdin.read()
        output_html_path = None
    else:
        output_html_path = get_html_output_path(input_path)
        if not os.path.exists(input_path):
            print(f"错误：文件不存在 - {input_path}", file=sys.stderr)
            sys.exit(1)
        with open(input_path, "r", encoding="utf-8") as f:
            markdown_input = f.read()

    result = format_markdown(markdown_input)

    if save_html and output_html_path:
        save_html_file(result, output_html_path)
        print(f"已保存 HTML 文件: {output_html_path}", file=sys.stderr)

    if sys.platform == 'win32':
        import io
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

    print(result)
