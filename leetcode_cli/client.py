"""LeetCode GraphQL API 客户端"""

import requests
import json
import re
from pathlib import Path
from typing import Optional, Dict, Any, List


class LeetCodeClient:
    """LeetCode API 客户端"""

    # 中国区端点
    BASE_URL_CN = "https://leetcode.cn/graphql"
    API_URL_CN = "https://leetcode.cn/api"

    # 国际区端点
    BASE_URL_GLOBAL = "https://leetcode.com/graphql"
    API_URL_GLOBAL = "https://leetcode.com/api"

    def __init__(self, config_path: str = "config.json"):
        self.config = self._load_config(config_path)
        self.region = self.config.get("leetcode_region", "cn")
        self.session = requests.Session()
        self.csrf_token = None

        # 根据区域设置端点
        if self.region == "cn":
            self.base_url = self.BASE_URL_CN
            self.api_url = self.API_URL_CN
            self.referer = "https://leetcode.cn"
        else:
            self.base_url = self.BASE_URL_GLOBAL
            self.api_url = self.API_URL_GLOBAL
            self.referer = "https://leetcode.com"

        # 自动加载 Cookie（从文件或配置）
        cookie = self._load_cookie_from_file()
        if cookie:
            self._load_cookie(cookie)

    def _load_cookie_from_file(self) -> Optional[str]:
        """从 cookie.txt 文件加载 Cookie"""
        cookie_file = Path(self.config.get("cookie_file", "./cookie.txt"))
        if cookie_file.exists():
            return cookie_file.read_text(encoding='utf-8').strip()
        # 兼容旧的配置方式
        if "cookie" in self.config:
            return self.config["cookie"]
        return None

    def _load_cookie(self, cookie: str):
        """加载 Cookie 到 session"""
        self.session.headers.update({
            "Cookie": cookie,
            "Referer": self.referer,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
            "Content-Type": "application/json"
        })

        # 提取 CSRF token
        match = re.search(r'csrftoken=([^;]+)', cookie)
        if match:
            self.csrf_token = match.group(1)
            self.session.headers["x-csrftoken"] = self.csrf_token

    def _load_config(self, config_path: str) -> Dict:
        """加载配置文件"""
        config_file = Path(config_path)
        if config_file.exists():
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def _get_headers(self) -> Dict[str, str]:
        """获取请求头"""
        headers = {
            "Content-Type": "application/json",
            "Referer": self.referer,
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        if self.csrf_token:
            headers["x-csrftoken"] = self.csrf_token
        return headers

    def login(self, cookie: str) -> bool:
        """
        通过 Cookie 登录

        Args:
            cookie: LeetCode 会话 cookie

        Returns:
            bool: 登录是否成功
        """
        self.session.headers.update({
            "Cookie": cookie,
            **self._get_headers()
        })

        # 提取 CSRF token
        match = re.search(r'csrftoken=([^;]+)', cookie)
        if match:
            self.csrf_token = match.group(1)

        # 验证登录状态
        try:
            user = self.get_current_user()
            return user is not None
        except Exception as e:
            print(f"登录验证失败：{e}")
            return False

    def get_current_user(self) -> Optional[Dict]:
        """获取当前用户信息"""
        # 中国区和国际区通用查询
        query = """
        {
            userStatus {
                username
                realName
                isSignedIn
            }
        }
        """
        result = self._execute_query(query)
        if result and "userStatus" in result:
            return result["userStatus"]
        return None

    def get_question(self, slug: str) -> Optional[Dict]:
        """
        获取题目详情

        Args:
            slug: 题目 slug (如 'two-sum')

        Returns:
            题目信息字典
        """
        # 中国区 API
        if self.region == "cn":
            query = """
            query questionData($titleSlug: String!) {
                question(titleSlug: $titleSlug) {
                    questionId
                    questionFrontendId
                    title
                    translatedTitle
                    titleSlug
                    content
                    translatedContent
                    difficulty
                    exampleTestcases
                    codeSnippets {
                        lang
                        langSlug
                        code
                    }
                    topicTags {
                        name
                        slug
                    }
                }
            }
            """
        else:
            # 国际区 API
            query = """
            query questionData($titleSlug: String!) {
                question(titleSlug: $titleSlug) {
                    questionId
                    questionFrontendId
                    title
                    titleSlug
                    content
                    difficulty
                    exampleTestcases
                    sampleTestCase
                    codeSnippets {
                        lang
                        langSlug
                        code
                    }
                    topicTags {
                        name
                        slug
                    }
                    companyTagStats
                }
            }
            """

        variables = {"titleSlug": slug}
        result = self._execute_query(query, variables)
        if result:
            return result.get("question")
        return None

    def get_problem_list(self, limit: int = 100, offset: int = 0) -> List[Dict]:
        """
        获取题目列表

        Args:
            limit: 获取数量
            offset: 偏移量

        Returns:
            题目列表
        """
        # 中国区使用 GraphQL
        if self.region == "cn":
            query = """
            query {
                allQuestions {
                    title
                    titleSlug
                    questionFrontendId
                    difficulty
                    acRate
                    status
                }
            }
            """
            result = self._execute_query(query, {})
            if result and "allQuestions" in result:
                return result.get("allQuestions", [])
            return []
        else:
            # 国际区 API
            query = """
            query problemsetQuestionList($limit: Int, $skip: Int) {
                problemsetQuestions: allQuestions(limit: $limit, skip: $skip) {
                    status
                    difficulty
                    formattedDifficulty
                    isFavor
                    paidOnly
                    questionFrontendId
                    title
                    titleSlug
                    topicTags {
                        name
                        slug
                    }
                    hasVideoSolution
                    hasSolution
                    acRate
                }
            }
            """
            variables = {"limit": limit, "skip": offset}
            result = self._execute_query(query, variables)
            if result:
                return result.get("problemsetQuestions", [])
        return []

    def submit_code(self, slug: str, code: str, lang: str) -> Optional[Dict]:
        """
        提交代码

        Args:
            slug: 题目 slug
            code: 代码内容
            lang: 编程语言 slug

        Returns:
            提交结果
        """
        # 中国区使用 interpret/submit API
        if self.region == "cn":
            return self._submit_via_api(slug, code, lang)
        else:
            # 国际区 API
            mutation = """
            mutation codeSubmission($titleSlug: String!, $typedCode: String!, $lang: String!) {
                codeSubmission(titleSlug: $titleSlug, typedCode: $typedCode, lang: $lang) {
                    submissionId
                    state
                }
            }
            """
            variables = {
                "titleSlug": slug,
                "typedCode": code,
                "lang": lang
            }
            result = self._execute_query(mutation, variables)
            if result:
                return result.get("codeSubmission")
        return None

    def _submit_via_api(self, slug: str, code: str, lang: str) -> Optional[Dict]:
        """通过 REST API 提交代码（中国区）"""
        # 首先运行代码获取 interpret_id
        url = f"https://leetcode.cn/api/problems/{slug}/interpret/"
        data = {
            "lang": lang,
            "code": code,
        }
        headers = self._get_headers()
        headers["Content-Type"] = "application/x-www-form-urlencoded; charset=UTF-8"
        headers["Referer"] = f"https://leetcode.cn/problems/{slug}/"

        import urllib.parse
        response = self.session.post(url, data=urllib.parse.urlencode(data), headers=headers)
        if response.status_code in [200, 201]:
            result = response.json()
            interpret_id = result.get("interpret_id")
            if interpret_id:
                # 然后提交
                return {"submissionId": interpret_id, "state": "PENDING"}
        return None

    def _check_submission_cn(self, submission_id: str) -> Optional[Dict]:
        """检查中国区提交状态"""
        url = f"https://leetcode.cn/api/submissions/{submission_id}/"
        headers = self._get_headers()
        headers["Referer"] = "https://leetcode.cn/"

        response = self.session.get(url, headers=headers)
        if response.status_code == 200:
            return response.json()
        return None

    def check_submission(self, submission_id: str) -> Optional[Dict]:
        """
        检查提交状态

        Args:
            submission_id: 提交 ID

        Returns:
            提交状态信息
        """
        # 中国区使用不同的 API
        if self.region == "cn":
            return self._check_submission_cn(submission_id)

        url = f"{self.api_url}/submissions/{submission_id}/detail/"
        response = self.session.get(url, headers=self._get_headers())
        if response.status_code == 200:
            return response.json()
        return None

    def run_code(self, slug: str, code: str, lang: str, test_input: str) -> Optional[Dict]:
        """
        运行测试用例

        Args:
            slug: 题目 slug
            code: 代码内容
            lang: 编程语言
            test_input: 测试输入

        Returns:
            运行结果
        """
        mutation = """
        mutation runCode($titleSlug: String!, $typedCode: String!, $lang: String!, $dataInput: String!) {
            runCode(titleSlug: $titleSlug, typedCode: $typedCode, lang: $lang, dataInput: $dataInput) {
                interpretId
                state
            }
        }
        """
        variables = {
            "titleSlug": slug,
            "typedCode": code,
            "lang": lang,
            "dataInput": test_input
        }
        result = self._execute_query(mutation, variables)
        if result:
            return result.get("runCode")
        return None

    def _execute_query(self, query: str, variables: Optional[Dict] = None) -> Optional[Dict]:
        """执行 GraphQL 查询"""
        payload = {
            "query": query,
            "variables": variables or {}
        }

        response = self.session.post(
            self.base_url,
            json=payload,
            headers=self._get_headers()
        )

        if response.status_code == 200:
            data = response.json()
            if "data" in data:
                return data["data"]
            elif "errors" in data:
                print(f"API 错误：{data['errors']}")
        else:
            print(f"请求失败：{response.status_code}")
            print(f"响应：{response.text[:500]}")

        return None

    def get_question_of_day(self) -> Optional[Dict]:
        """获取每日一句"""
        query = """
        query questionOfToday {
            activeDailyCodingChallengeQuestion {
                date
                userStatus
                link
                question {
                    acRate
                    difficulty
                    freqBar
                    frontendQuestionId: questionFrontendId
                    isFavor
                    paidOnly
                    status
                    title
                    titleSlug
                    topicTags {
                        name
                        id
                        slug
                    }
                    hasVideoSolution
                    hasSolution
                }
            }
        }
        """
        result = self._execute_query(query)
        if result:
            return result.get("activeDailyCodingChallengeQuestion")
        return None
