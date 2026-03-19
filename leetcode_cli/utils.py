"""工具函数模块"""

import os
import re
from pathlib import Path
from typing import Optional


def slug_to_folder_name(slug: str) -> str:
    """将题目 slug 转换为文件夹名"""
    return slug.replace('-', '_')


def parse_problem_id(slug_or_id: str) -> Optional[str]:
    """
    解析题目 ID 或 slug

    Args:
        slug_or_id: 题目 ID (如 '1') 或 slug (如 'two-sum')

    Returns:
        解析后的标识符
    """
    # 如果是纯数字，尝试通过 API 获取 slug
    if slug_or_id.isdigit():
        return slug_or_id
    return slug_or_id


def extract_code_from_file(file_path: str) -> tuple[str, str]:
    """
    从文件中提取代码和语言类型

    Args:
        file_path: 代码文件路径

    Returns:
        (code, language) 元组
    """
    path = Path(file_path)
    code = path.read_text(encoding='utf-8')

    # 根据扩展名判断语言
    lang_map = {
        '.py': 'python3',
        '.cpp': 'cpp',
        '.c': 'c',
        '.java': 'java',
        '.js': 'javascript',
        '.ts': 'typescript',
        '.go': 'golang',
        '.rs': 'rust',
        '.cs': 'csharp',
    }

    lang = lang_map.get(path.suffix.lower(), 'python3')
    return code, lang


def format_difficulty(difficulty: str) -> str:
    """格式化难度显示"""
    difficulty_map = {
        'EASY': '简单',
        'MEDIUM': '中等',
        'HARD': '困难'
    }
    return difficulty_map.get(difficulty.upper(), difficulty)


def format_status(status: str) -> str:
    """格式化状态显示"""
    status_map = {
        'ac': '通过',
        'wa': '解答错误',
        'tle': '超出时间限制',
        'mle': '超出内存限制',
        're': '运行时错误',
        'ce': '编译错误',
        'ole': '输出超出限制',
        'pc': '待判定'
    }
    return status_map.get(status.lower(), status)


def clean_html(html_content: str) -> str:
    """清理 HTML 标签，转换为纯文本"""
    # 移除 HTML 标签
    text = re.sub(r'<[^>]+>', '', html_content)
    # 解码 HTML 实体
    text = text.replace('&nbsp;', ' ')
    text = text.replace('&quot;', '"')
    text = text.replace('&#39;', "'")
    text = text.replace('&amp;', '&')
    text = text.replace('&lt;', '<')
    text = text.replace('&gt;', '>')
    # 清理多余空白
    text = re.sub(r'\n\s*\n', '\n\n', text)
    return text.strip()


def get_language_extension(lang: str) -> str:
    """根据语言获取文件扩展名"""
    ext_map = {
        'python3': '.py',
        'python': '.py',
        'cpp': '.cpp',
        'c': '.c',
        'java': '.java',
        'javascript': '.js',
        'typescript': '.ts',
        'golang': '.go',
        'rust': '.rs',
        'csharp': '.cs',
    }
    return ext_map.get(lang.lower(), '.txt')
