#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LeetCode CLI 入口 - Windows 兼容版本"""

import sys
import os

# 确保使用 UTF-8 编码
if sys.platform == 'win32':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')
    sys.stderr = codecs.getwriter('utf-8')(sys.stderr.buffer, 'strict')

from leetcode_cli.commands import main

if __name__ == '__main__':
    main()
