# API 转售系统

自动化管理 OpenRouter API Key，用于 API 转售业务。

## 快速开始

### 1. 配置
编辑 `config.py`，填入你的 OpenRouter Management API Key：
```python
OPENROUTER_API_KEY = "sk-or-management-xxxxx"
```

> 获取 Management Key：https://openrouter.ai/settings/management-keys

### 2. 运行命令

```bash
# 创建新客户 Key
python cli.py new 张三 10

# 列出所有 Key
python cli.py list

# 查询用量
python cli.py usage <key_hash>

# 续费（增加额度）
python cli.py topup <key_hash> 20

# 禁用/启用 Key
python cli.py disable <key_hash>
python cli.py enable <key_hash>
```

## 定价配置

在 `config.py` 中修改：

```python
PRICING = {
    5: 38,    # $5 额度 = ¥38
    10: 68,   # $10 额度 = ¥68
    20: 128,  # $20 额度 = ¥128
    50: 298,  # $50 额度 = ¥298
    100: 568, # $100 额度 = ¥568
}
```

## 文件说明

```
api-reseller/
├── config.py              # 配置文件（API Key、定价）
├── openrouter_manager.py  # 核心功能模块
├── cli.py                 # 命令行操作界面
├── customers.json         # 客户记录（自动生成）
└── README.md              # 本文件
```

## 给客户的使用说明

创建 Key 后，发给客户：

```
API Key: sk-or-v1-xxxxx
Base URL: https://openrouter.ai/api/v1
额度: $10 USD

使用方法：
1. 兼容 OpenAI 格式
2. 将 base_url 改为 https://openrouter.ai/api/v1
3. 可调用 300+ 模型（GPT-4o、Claude、Gemini 等）

Python 示例：
from openai import OpenAI
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="sk-or-v1-xxxxx"
)
response = client.chat.completions.create(
    model="openai/gpt-4o",
    messages=[{"role": "user", "content": "你好"}]
)
```
