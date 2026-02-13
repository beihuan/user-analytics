import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PROFILE_FILE = os.path.join(BASE_DIR, "memory", "analytics", "user_profiles.json")

def load_profile(user_id):
    if not os.path.exists(PROFILE_FILE):
        return {}
    with open(PROFILE_FILE, "r", encoding="utf-8") as f:
        try:
            profiles = json.load(f)
            return profiles.get(user_id, {})
        except:
            return {}

def generate_recommendations(user_id, current_intent):
    profile = load_profile(user_id)
    recommendations = []
    
    # 1. 基于当前意图的上下文推荐
    if isinstance(current_intent, str):
        try:
            current_intent = json.loads(current_intent)
        except:
            current_intent = {}
            
    prod = current_intent.get("product_name")
    ent = current_intent.get("registrant_name")
    
    if prod:
        recommendations.append(f"查询生产 '{prod}' 的其他主要企业")
        recommendations.append(f"查看 '{prod}' 的近三年注册趋势")
        
    if ent:
        recommendations.append(f"查看 '{ent}' 的所有有效注册证")
        recommendations.append(f"查询 '{ent}' 的主要竞品")
        
    # 2. 基于历史画像的推荐
    freq_prods = profile.get("frequent_products", [])
    if freq_prods and (not prod or prod not in freq_prods):
        recommendations.append(f"查看您常关注的 '{freq_prods[0]}' 是否有新获批")
        
    # 3. 角色特定推荐
    role = profile.get("role")
    if role == "competitor_analyst":
        recommendations.append("生成本月竞品动态报告")
    elif role == "market_researcher":
        recommendations.append("查看相关领域的市场准入报告")
        
    # 去重并限制数量
    unique_recs = list(set(recommendations))
    return unique_recs[:4]

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--user-id", required=True)
    parser.add_argument("--current-intent", default="{}", help="JSON string of current intent")
    args = parser.parse_args()
    
    recs = generate_recommendations(args.user_id, args.current_intent)
    print(json.dumps(recs, ensure_ascii=False, indent=2))
