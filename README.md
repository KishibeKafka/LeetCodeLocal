# LeetCode CLI - 本地刷题工具

一个命令行工具，让你可以在本地刷 LeetCode 题目并在线提交。

## 功能特点

- 📥 **下载题目** - 将 LeetCode 题目下载到本地
- ✏️ **本地编辑** - 使用你喜欢的编辑器写代码
- 📤 **在线提交** - 提交代码到 LeetCode 并查看结果
- 📋 **题目列表** - 浏览可做的题目
- 📅 **每日一题** - 获取每日挑战题目
- 🔐 **登录管理** - Cookie 登录，保存会话

## 安装

```bash
cd leetcode
pip install -r requirements.txt
```

## 配置

编辑 `config.json` 文件：

```json
{
    "leetcode_region": "cn",        // "cn" 中国区 或 "global" 国际区
    "default_language": "python3",   // 默认编程语言
    "problems_dir": "./problems",    // 题目保存目录
    "submissions_dir": "./submissions"
}
```

## 使用方法

### 1. 登录

```bash
python main.py login
```

输入你的 LeetCode Cookie（在浏览器开发者工具中获取）。

### 2. 查看题目列表

```bash
python main.py list
python main.py list -n 100          # 显示 100 题
python main.py list -d easy         # 只看简单题
```

### 3. 下载题目

```bash
python main.py pull 1               # 通过题号下载
python main.py pull two-sum         # 通过 slug 下载
python main.py pull 1 -l cpp        # 指定 C++ 语言
```

题目会下载到 `problems/` 目录，包含：
- `README.md` - 题目描述
- `solution.py` (或其他语言) - 代码模板
- `testcases.txt` - 测试用例

### 4. 编辑代码

在你喜欢的编辑器中打开 `problems/xxx/solution.py` 编写代码。

### 5. 提交代码

```bash
python main.py submit problems/two_sum/solution.py
```

会自动推断题目，也可以手动指定：

```bash
python main.py submit solution.py --slug two-sum
```

### 6. 查看每日一题

```bash
python main.py today
python main.py pull $(leetcode today --slug)  # 下载今日题目
```

### 7. 查看用户信息

```bash
python main.py info
```

## 命令速查

| 命令 | 说明 |
|------|------|
| `login` | 登录 LeetCode |
| `list` | 查看题目列表 |
| `pull <id>` | 下载题目 |
| `submit <file>` | 提交代码 |
| `run <file>` | 运行测试 |
| `status <id>` | 查看提交状态 |
| `today` | 每日一题 |
| `info` | 用户信息 |

## 支持的语言

- Python 3
- C++
- Java
- JavaScript
- TypeScript
- Go
- Rust
- C#

在 `config.json` 中修改 `default_language` 设置默认语言。

## 获取 Cookie

### 中国区 (leetcode.cn)
1. 访问 https://leetcode.cn 并登录
2. 按 F12 打开开发者工具
3. 切换到 Network 标签
4. 刷新页面，找到任意请求
5. 复制 Request Headers 中的 Cookie

### 国际区 (leetcode.com)
1. 访问 https://leetcode.com 并登录
2. 同样方法获取 Cookie

## 项目结构

```
leetcode/
├── leetcode_cli/
│   ├── __init__.py
│   ├── client.py        # API 客户端
│   ├── commands.py      # CLI 命令
│   └── utils.py         # 工具函数
├── problems/            # 下载的题目
├── submissions/         # 提交记录
├── config.json          # 配置文件
├── main.py              # 入口文件
├── requirements.txt     # 依赖
└── README.md
```

## 注意事项

- Cookie 有有效期，失效后请重新登录
- 频繁请求可能触发反爬机制
- 中国区和国际区 API 不同，请在配置中指定

## License

MIT
