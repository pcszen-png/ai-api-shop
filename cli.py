# -*- coding: utf-8 -*-
"""
API 转售系统 - 命令行操作界面
用法：python cli.py [命令] [参数]
"""

import sys
import json
from openrouter_manager import (
    create_key, list_keys, get_key_usage,
    disable_key, enable_key, update_key_limit,
    delete_key, save_customer_record
)
from config import PRICING


def cmd_new(args):
    """新建客户 Key：python cli.py new <客户名> <额度USD>"""
    if len(args) < 2:
        print("用法: python cli.py new <客户名> <额度USD>")
        print("示例: python cli.py new 张三 10")
        return
    
    customer_name = args[0]
    limit_usd = float(args[1])
    
    # 计算建议人民币售价
    suggested_cny = None
    for usd, cny in sorted(PRICING.items()):
        if usd >= limit_usd:
            suggested_cny = cny
            break
    
    print(f"正在为 [{customer_name}] 创建 ${limit_usd} 额度的 API Key...")
    key_info = create_key(customer_name, limit_usd)
    
    print("\n" + "="*50)
    print(f"✅ Key 创建成功！")
    print(f"   客户名称: {customer_name}")
    print(f"   API Key:  {key_info['key']}")
    print(f"   额度上限: ${key_info['limit']}")
    print(f"   Key Hash: {key_info['hash']}")
    if suggested_cny:
        print(f"   建议售价: ¥{suggested_cny}")
    print("="*50)
    print("⚠️  请立即复制 API Key，关闭后无法再次查看！")
    
    # 询问是否保存记录
    paid = input(f"\n客户实际付款金额（人民币，回车跳过）: ").strip()
    if paid:
        save_customer_record(customer_name, key_info, float(paid))
    
    print("\n📋 发给客户的使用说明：")
    print("-"*50)
    print(f"API Key: {key_info['key']}")
    print(f"Base URL: https://openrouter.ai/api/v1")
    print(f"额度: ${key_info['limit']} USD")
    print(f"兼容 OpenAI 格式，将 base_url 改为上面地址即可")
    print("-"*50)


def cmd_list(args):
    """列出所有 Key：python cli.py list"""
    print("=== 所有 API Key ===\n")
    keys = list_keys()
    if not keys:
        print("暂无 Key")
        return
    
    for i, k in enumerate(keys, 1):
        status = "🔴 已禁用" if k.get("disabled") else "🟢 正常"
        remaining = k.get("limit_remaining", "N/A")
        limit = k.get("limit", "N/A")
        print(f"{i}. {k['name']}")
        print(f"   状态: {status} | 剩余: ${remaining} / ${limit}")
        print(f"   Hash: {k['hash']}")
        print()


def cmd_usage(args):
    """查询用量：python cli.py usage <key_hash>"""
    if not args:
        print("用法: python cli.py usage <key_hash>")
        return
    
    info = get_key_usage(args[0])
    print(f"=== Key 用量详情 ===")
    print(f"名称:     {info['name']}")
    print(f"状态:     {'已禁用' if info['disabled'] else '正常'}")
    print(f"总额度:   ${info['limit']}")
    print(f"剩余额度: ${info['limit_remaining']}")
    print(f"累计消耗: ${info['usage']}")
    print(f"本月消耗: ${info['usage_monthly']}")


def cmd_disable(args):
    """禁用 Key：python cli.py disable <key_hash>"""
    if not args:
        print("用法: python cli.py disable <key_hash>")
        return
    disable_key(args[0])
    print(f"✅ Key 已禁用: {args[0]}")


def cmd_enable(args):
    """启用 Key：python cli.py enable <key_hash>"""
    if not args:
        print("用法: python cli.py enable <key_hash>")
        return
    enable_key(args[0])
    print(f"✅ Key 已启用: {args[0]}")


def cmd_topup(args):
    """续费（增加额度）：python cli.py topup <key_hash> <新额度USD>"""
    if len(args) < 2:
        print("用法: python cli.py topup <key_hash> <新额度USD>")
        return
    update_key_limit(args[0], float(args[1]))
    print(f"✅ 额度已更新为 ${args[1]}: {args[0]}")


def cmd_help(args):
    print("""
=== API 转售系统 命令行工具 ===

命令列表:
  new <客户名> <额度USD>    为新客户创建 API Key
  list                      列出所有 Key 及状态
  usage <key_hash>          查询某个 Key 的用量
  disable <key_hash>        禁用某个 Key（欠费/违规）
  enable <key_hash>         重新启用某个 Key
  topup <key_hash> <额度>   修改 Key 额度（续费）
  help                      显示此帮助

示例:
  python cli.py new 张三 10
  python cli.py list
  python cli.py usage abc123
  python cli.py topup abc123 20
""")


COMMANDS = {
    "new": cmd_new,
    "list": cmd_list,
    "usage": cmd_usage,
    "disable": cmd_disable,
    "enable": cmd_enable,
    "topup": cmd_topup,
    "help": cmd_help,
}

if __name__ == "__main__":
    if len(sys.argv) < 2:
        cmd_help([])
        sys.exit(0)
    
    cmd = sys.argv[1].lower()
    args = sys.argv[2:]
    
    if cmd not in COMMANDS:
        print(f"未知命令: {cmd}")
        cmd_help([])
        sys.exit(1)
    
    try:
        COMMANDS[cmd](args)
    except Exception as e:
        print(f"❌ 错误: {e}")
        sys.exit(1)
