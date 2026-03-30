# -*- coding: utf-8 -*-
"""
API 转售系统 - 核心功能
自动创建/管理 OpenRouter API Key
"""

import requests
import json
import datetime
import os
from config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, DEFAULT_KEY_CONFIG

HEADERS = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json"
}


def create_key(customer_name: str, limit_usd: float, limit_reset: str = "monthly") -> dict:
    """
    为客户创建一个新的 API Key
    
    :param customer_name: 客户名称（用于标识）
    :param limit_usd: 额度上限（美元）
    :param limit_reset: 重置周期 monthly / weekly / daily
    :return: {"key": "sk-or-...", "hash": "...", "name": "..."}
    """
    payload = {
        "name": f"{customer_name} - {datetime.datetime.now().strftime('%Y%m%d%H%M%S')}",
        "limit": limit_usd,
        "limit_reset": limit_reset,
    }
    resp = requests.post(f"{OPENROUTER_BASE_URL}/keys", headers=HEADERS, json=payload)
    resp.raise_for_status()
    data = resp.json()
    return {
        "key": data.get("key"),       # 完整 Key（只在创建时返回一次！）
        "hash": data.get("hash"),
        "name": data.get("name"),
        "limit": data.get("limit"),
        "limit_reset": data.get("limit_reset"),
    }


def list_keys(offset: int = 0) -> list:
    """列出所有 API Key"""
    resp = requests.get(f"{OPENROUTER_BASE_URL}/keys?offset={offset}", headers=HEADERS)
    resp.raise_for_status()
    return resp.json().get("data", [])


def get_key_usage(key_hash: str) -> dict:
    """查询某个 Key 的用量"""
    resp = requests.get(f"{OPENROUTER_BASE_URL}/keys/{key_hash}", headers=HEADERS)
    resp.raise_for_status()
    data = resp.json()
    return {
        "name": data.get("name"),
        "limit": data.get("limit"),
        "limit_remaining": data.get("limit_remaining"),
        "usage": data.get("usage"),
        "usage_monthly": data.get("usage_monthly"),
        "disabled": data.get("disabled"),
    }


def disable_key(key_hash: str) -> bool:
    """禁用某个 Key（客户欠费/违规时使用）"""
    resp = requests.patch(
        f"{OPENROUTER_BASE_URL}/keys/{key_hash}",
        headers=HEADERS,
        json={"disabled": True}
    )
    resp.raise_for_status()
    return True


def enable_key(key_hash: str) -> bool:
    """重新启用某个 Key"""
    resp = requests.patch(
        f"{OPENROUTER_BASE_URL}/keys/{key_hash}",
        headers=HEADERS,
        json={"disabled": False}
    )
    resp.raise_for_status()
    return True


def update_key_limit(key_hash: str, new_limit: float) -> bool:
    """修改 Key 的额度上限（客户续费时使用）"""
    resp = requests.patch(
        f"{OPENROUTER_BASE_URL}/keys/{key_hash}",
        headers=HEADERS,
        json={"limit": new_limit}
    )
    resp.raise_for_status()
    return True


def delete_key(key_hash: str) -> bool:
    """删除某个 Key"""
    resp = requests.delete(f"{OPENROUTER_BASE_URL}/keys/{key_hash}", headers=HEADERS)
    resp.raise_for_status()
    return True


def save_customer_record(customer_name: str, key_info: dict, amount_cny: float):
    """保存客户记录到本地 JSON 文件"""
    record_file = "customers.json"
    
    if os.path.exists(record_file):
        with open(record_file, "r", encoding="utf-8") as f:
            records = json.load(f)
    else:
        records = []
    
    records.append({
        "customer_name": customer_name,
        "created_at": datetime.datetime.now().isoformat(),
        "key_hash": key_info["hash"],
        "key_name": key_info["name"],
        "limit_usd": key_info["limit"],
        "paid_cny": amount_cny,
        "status": "active"
    })
    
    with open(record_file, "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)
    
    print(f"✅ 客户记录已保存: {customer_name}")


if __name__ == "__main__":
    # 测试：列出所有 Key
    print("=== 当前所有 API Key ===")
    keys = list_keys()
    for k in keys:
        print(f"  [{k['name']}] 剩余: ${k.get('limit_remaining', 'N/A')} / ${k.get('limit', 'N/A')} | 禁用: {k.get('disabled')}")
