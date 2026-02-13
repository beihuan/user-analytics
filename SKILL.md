---
name: user-analytics
description: 用户行为分析、查询推荐与画像管理服务。不直接面向用户，而是作为后台服务被其他 Agent 调用。
version: 0.1.0
user-invocable: false
disable-model-invocation: true
---

# User Analytics Skill

本 Skill 负责管理用户记忆、构建用户画像，并基于此提供智能推荐。

## 核心功能

1.  **Log Query**: 记录用户的查询意图和结果。
2.  **Analyze Profile**: 异步更新用户画像（角色、偏好）。
3.  **Recommend**: 基于画像和当前上下文生成推荐查询。

## 使用接口

### 1. 记录查询日志
```bash
python scripts/query_logger.py '{"user_id": "u123", "intent": {"product_name": "CT"}}'
```
或者通过管道：
```bash
echo '{"user_id": "u123", ...}' | python scripts/query_logger.py
```

### 2. 更新用户画像
```bash
python scripts/profile_analyzer.py --user-id "u123"
```

### 3. 获取推荐
```bash
python scripts/recommender.py --user-id "u123" --current-intent '{"product_name": "CT"}'
```

## 数据存储
*   **Logs**: `skills/memory/queries/YYYY-MM-DD.jsonl`
*   **Profiles**: `skills/memory/analytics/user_profiles.json`
