"""命令行界面模块"""

import argparse
import json
import os
import sys
import time
from pathlib import Path
from typing import Optional

from .client import LeetCodeClient
from .utils import (
    slug_to_folder_name,
    format_difficulty,
    format_status,
    clean_html,
    get_language_extension,
    extract_code_from_file,
)


class LeetCodeCLI:
    """LeetCode 命令行工具"""

    def __init__(self):
        self.client = LeetCodeClient()
        self.config = self.client.config

    def run(self):
        """运行 CLI"""
        parser = self._create_parser()
        args = parser.parse_args()

        if not hasattr(args, 'func'):
            parser.print_help()
            return

        try:
            args.func(args)
        except KeyboardInterrupt:
            print("\n操作已取消")
        except Exception as e:
            print(f"错误：{e}")
            sys.exit(1)

    def _create_parser(self) -> argparse.ArgumentParser:
        """创建参数解析器"""
        parser = argparse.ArgumentParser(
            prog='leetcode',
            description='LeetCode 本地刷题工具',
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
使用示例:
  leetcode login                    # 登录
  leetcode list                     # 查看题目列表
  leetcode pull 1                   # 下载第 1 题
  leetcode pull two-sum             # 下载 two-sum 题目
  leetcode submit solution.py       # 提交代码
  leetcode today                    # 查看每日一题
            """
        )

        subparsers = parser.add_subparsers(dest='command', help='可用命令')

        # login 命令
        login_parser = subparsers.add_parser('login', help='登录 LeetCode')
        login_parser.add_argument('--cookie', '-c', help='会话 Cookie')
        login_parser.set_defaults(func=self.cmd_login)

        # list 命令
        list_parser = subparsers.add_parser('list', help='查看题目列表')
        list_parser.add_argument('--limit', '-n', type=int, default=50, help='显示数量')
        list_parser.add_argument('--difficulty', '-d', choices=['easy', 'medium', 'hard'], help='难度筛选')
        list_parser.add_argument('--status', '-s', choices=['ac', 'notac', 'todo'], help='状态筛选')
        list_parser.set_defaults(func=self.cmd_list)

        # pull 命令
        pull_parser = subparsers.add_parser('pull', help='下载题目到本地')
        pull_parser.add_argument('id', help='题目 ID 或 slug')
        pull_parser.add_argument('--lang', '-l', help='编程语言')
        pull_parser.set_defaults(func=self.cmd_pull)

        # submit 命令
        submit_parser = subparsers.add_parser('submit', help='提交代码')
        submit_parser.add_argument('file', help='代码文件路径')
        submit_parser.add_argument('--slug', '-s', help='题目 slug (可选，自动检测)')
        submit_parser.set_defaults(func=self.cmd_submit)

        # run 命令
        run_parser = subparsers.add_parser('run', help='运行测试用例')
        run_parser.add_argument('file', help='代码文件路径')
        run_parser.add_argument('--input', '-i', help='测试输入')
        run_parser.set_defaults(func=self.cmd_run)

        # status 命令
        status_parser = subparsers.add_parser('status', help='查看提交状态')
        status_parser.add_argument('submission_id', help='提交 ID')
        status_parser.set_defaults(func=self.cmd_status)

        # today 命令
        today_parser = subparsers.add_parser('today', help='查看每日一题')
        today_parser.set_defaults(func=self.cmd_today)

        # info 命令
        info_parser = subparsers.add_parser('info', help='查看用户信息')
        info_parser.set_defaults(func=self.cmd_info)

        return parser

    def cmd_login(self, args):
        """登录命令"""
        if args.cookie:
            cookie = args.cookie
        else:
            print("请输入 LeetCode Cookie:")
            print("获取方法：登录 LeetCode 后，在浏览器开发者工具中复制 Cookie")
            cookie = input("Cookie: ").strip()

        if not cookie:
            print("Cookie 不能为空")
            return

        # 保存到配置
        self.config['cookie'] = cookie
        with open('config.json', 'w', encoding='utf-8') as f:
            json.dump(self.config, f, indent=2)

        if self.client.login(cookie):
            user = self.client.get_current_user()
            if user:
                print(f"登录成功！欢迎，{user.get('username', '用户')}")
                if user.get('isPremium'):
                    print("✓  premium 会员")
        else:
            print("登录失败，请检查 Cookie 是否有效")

    def cmd_list(self, args):
        """列表命令"""
        print("正在获取题目列表...")

        problems = self.client.get_problem_list(limit=args.limit)

        if not problems:
            print("未获取到题目，请检查登录状态")
            return

        # 打印表头
        print(f"\n{'ID':<6} {'状态':<6} {'标题':<40} {'难度':<6} {'通过率':<8}")
        print("-" * 70)

        for p in problems:
            status = p.get('status', '')
            status_display = '✓' if status == 'ac' else ('·' if status else '')
            title = f"{p.get('title', 'N/A')}"
            difficulty = format_difficulty(p.get('difficulty', ''))
            ac_rate = f"{p.get('acRate', 0):.1f}%"

            # 截断长标题
            if len(title) > 38:
                title = title[:35] + '...'

            print(f"{p.get('questionFrontendId', 'N/A'):<6} {status_display:<6} {title:<40} {difficulty:<6} {ac_rate:<8}")

        print(f"\n共 {len(problems)} 道题目")

    def cmd_pull(self, args):
        """拉取题目命令"""
        problem_id = args.id

        # 如果是数字 ID，需要先获取 slug
        slug = problem_id
        if problem_id.isdigit():
            print(f"正在通过 ID {problem_id} 查找题目...")
            # 尝试通过列表匹配
            problems = self.client.get_problem_list(limit=500)
            for p in problems:
                if str(p.get('questionFrontendId')) == problem_id:
                    slug = p.get('titleSlug')
                    break
            else:
                print(f"未找到 ID 为 {problem_id} 的题目")
                return

        print(f"正在获取题目：{slug}")
        question = self.client.get_question(slug)

        if not question:
            print(f"题目 {slug} 不存在或无法获取")
            return

        # 创建题目目录
        folder_name = slug_to_folder_name(slug)
        problems_dir = Path(self.config.get('problems_dir', './problems'))
        problem_path = problems_dir / folder_name
        problem_path.mkdir(parents=True, exist_ok=True)

        # 保存题目描述
        content = question.get('content', '')
        title = question.get('title', slug)
        difficulty = question.get('difficulty', 'Unknown')
        frontend_id = question.get('questionFrontendId', '?')

        description = f"# {frontend_id}. {title}\n\n"
        description += f"**难度**: {format_difficulty(difficulty)}\n\n"
        description += f"---\n\n"
        description += clean_html(content)

        desc_file = problem_path / 'README.md'
        desc_file.write_text(description, encoding='utf-8')
        print(f"✓ 题目描述已保存到 {desc_file}")

        # 保存代码模板
        lang = args.lang or self.config.get('default_language', 'python3')
        code_snippets = question.get('codeSnippets', [])
        template_code = None

        for snippet in code_snippets:
            if snippet.get('langSlug') == lang:
                template_code = snippet.get('code')
                break

        if not template_code:
            # 使用默认模板
            templates = self.config.get('code_template', {})
            template_code = templates.get(lang, "# TODO: 实现代码\n")

        ext = get_language_extension(lang)
        code_file = problem_path / f"solution{ext}"

        # 添加题目信息注释
        header = f"// {frontend_id}. {title}\n// https://leetcode.cn/problems/{slug}/\n\n" if ext in ['.cpp', '.c', '.java'] else \
                 f"# {frontend_id}. {title}\n# https://leetcode.cn/problems/{slug}/\n\n"

        code_file.write_text(header + template_code, encoding='utf-8')
        print(f"✓ 代码模板已保存到 {code_file}")

        # 保存测试用例
        testcases = question.get('exampleTestcases') or question.get('sampleTestCase', '')
        if testcases:
            test_file = problem_path / 'testcases.txt'
            test_file.write_text(testcases, encoding='utf-8')
            print(f"✓ 测试用例已保存到 {test_file}")

        print(f"\n题目已下载到：{problem_path}")

    def cmd_submit(self, args):
        """提交命令"""
        file_path = args.file

        if not Path(file_path).exists():
            print(f"文件不存在：{file_path}")
            return

        # 提取代码和语言
        code, lang = extract_code_from_file(file_path)

        # 尝试从文件路径推断题目 slug
        slug = args.slug
        if not slug:
            # 从路径推断
            path = Path(file_path)
            parent = path.parent.name
            slug = parent.replace('_', '-')

        if not slug:
            print("无法确定题目 slug，请使用 --slug 参数指定")
            return

        print(f"正在提交到 {slug}...")
        result = self.client.submit_code(slug, code, lang)

        if result:
            submission_id = result.get('submissionId')
            print(f"提交已发送，ID: {submission_id}")
            print("正在等待结果...")

            # 轮询结果
            for _ in range(60):
                time.sleep(0.5)
                status_result = self.client.check_submission(submission_id)
                if status_result:
                    # 中国区 API
                    if self.client.region == "cn":
                        state = status_result.get('state')
                        if status_result.get('status_code') == 10:  # 10 = Accepted/Done
                            self._print_submission_result_cn(status_result)
                            break
                        elif status_result.get('state') in ['FAILURE', 'ERROR']:
                            print(f"提交失败：{status_result.get('error')}")
                            break
                    else:
                        state = status_result.get('state', 'UNKNOWN')
                        if state in ['SUCCESS', 'MEMORY_LIMIT_EXCEEDED', 'TIME_LIMIT_EXCEEDED',
                                     'RUNTIME_ERROR', 'COMPILE_ERROR', 'WRONG_ANSWER']:
                            self._print_submission_result(status_result)
                            break
            else:
                print("等待结果超时")
        else:
            print("提交失败")

    def cmd_run(self, args):
        """运行测试命令"""
        file_path = args.file

        if not Path(file_path).exists():
            print(f"文件不存在：{file_path}")
            return

        code, lang = extract_code_from_file(file_path)

        # 尝试推断题目 slug
        path = Path(file_path)
        slug = path.parent.name.replace('_', '-')

        test_input = args.input
        if not test_input:
            # 尝试读取 testcases.txt
            testcase_file = path.parent / 'testcases.txt'
            if testcase_file.exists():
                test_input = testcase_file.read_text(encoding='utf-8').split('\n')[0]

        if not test_input:
            print("请提供测试输入，使用 -i 参数")
            return

        print(f"正在运行测试...")
        result = self.client.run_code(slug, code, lang, test_input)

        if result:
            print(f"运行 ID: {result.get('interpretId')}")
            print("状态：", result.get('state', 'UNKNOWN'))
        else:
            print("运行失败")

    def cmd_status(self, args):
        """状态查询命令"""
        submission_id = args.submission_id

        result = self.client.check_submission(submission_id)
        if result:
            self._print_submission_result(result)
        else:
            print("无法获取提交状态")

    def cmd_today(self, args):
        """每日一题命令"""
        print("正在获取每日一题...")
        today = self.client.get_question_of_day()

        if today:
            date = today.get('date', '今日')
            question = today.get('question', {})
            title = question.get('title', 'Unknown')
            slug = question.get('titleSlug', '')
            difficulty = format_difficulty(question.get('difficulty', ''))

            print(f"\n📅 {date} 每日一题")
            print(f"   {title}")
            print(f"   难度：{difficulty}")
            print(f"   slug: {slug}")
            print(f"\n   使用 leetcode pull {slug} 下载题目")
        else:
            print("无法获取每日一题")

    def cmd_info(self, args):
        """用户信息命令"""
        user = self.client.get_current_user()

        if user:
            print("\n=== 用户信息 ===")
            print(f"用户名：{user.get('username', 'N/A')}")
            print(f"真实姓名：{user.get('realName', 'N/A')}")
            print(f"用户 ID: {user.get('userId', 'N/A')}")
            print(f"已登录：{'是' if user.get('isSignedIn') else '否'}")
            print(f"Premium: {'是' if user.get('isPremium') else '否'}")
        else:
            print("未登录或无法获取用户信息")
            print("使用 leetcode login 登录")

    def _print_submission_result(self, result: dict):
        """打印提交结果（国际区）"""
        status = format_status(result.get('status_code', ''))
        runtime = result.get('status_runtime', 'N/A')
        memory = result.get('status_memory', 'N/A')
        lang = result.get('lang', 'N/A')

        print(f"\n=== 提交结果 ===")
        print(f"状态：{status}")
        print(f"运行时间：{runtime}")
        print(f"内存使用：{memory}")
        print(f"语言：{lang}")

        # 显示测试用例结果
        if 'total_testcases' in result:
            total = result.get('total_testcases', 0)
            passed = result.get('passed_testcases', 0)
            print(f"测试用例：{passed}/{total}")

        # 显示错误信息
        if result.get('compile_error'):
            print(f"\n编译错误:\n{result['compile_error']}")
        elif result.get('runtime_error'):
            print(f"\n运行时错误:\n{result['runtime_error']}")
        elif result.get('wrong_answer'):
            print(f"\n解答错误")

    def _print_submission_result_cn(self, result: dict):
        """打印提交结果（中国区）"""
        status_code = result.get('status_code')
        status_msg = result.get('status_msg', 'Unknown')
        runtime = result.get('status_runtime', 'N/A')
        memory = result.get('status_memory', 'N/A')

        print(f"\n=== 提交结果 ===")
        print(f"状态：{status_msg}")
        print(f"运行时间：{runtime}")
        print(f"内存使用：{memory}")

        # 显示测试用例结果
        total = result.get('total_testcases', 0)
        passed = result.get('passed_testcases', 0)
        print(f"测试用例：{passed}/{total}")

        # 显示错误信息
        if result.get('compile_error'):
            print(f"\n编译错误:\n{result['compile_error']}")
        elif result.get('runtime_error'):
            print(f"\n运行时错误:\n{result['runtime_error']}")
        elif status_code != 10:  # 10 = Accepted
            print(f"\n解答错误")


def main():
    """入口函数"""
    cli = LeetCodeCLI()
    cli.run()


if __name__ == '__main__':
    main()
