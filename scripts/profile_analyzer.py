import json
import os
import sys
from collections import Counter
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MEMORY_DIR = os.path.join(BASE_DIR, "memory")
QUERIES_DIR = os.path.join(MEMORY_DIR, "queries")
PROFILE_FILE = os.path.join(MEMORY_DIR, "analytics", "user_profiles.json")

def load_all_queries(user_id=None):
    all_queries = []
    if not os.path.exists(QUERIES_DIR):
        return []
        
    for filename in os.listdir(QUERIES_DIR):
        if filename.endswith(".jsonl"):
            filepath = os.path.join(QUERIES_DIR, filename)
            with open(filepath, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        entry = json.loads(line)
                        if user_id and entry.get("user_id") != user_id:
                            continue
                        all_queries.append(entry)
                    except:
                        continue
    return all_queries

def analyze_profile(user_id):
    queries = load_all_queries(user_id)
    if not queries:
        return {"user_id": user_id, "status": "new_user"}
        
    # 提取意图中的关键词
    products = []
    enterprises = []
    
    for q in queries:
        intent = q.get("intent", {})
        if isinstance(intent, str):
            try:
                intent = json.loads(intent)
            except:
                pass
        
        if isinstance(intent, dict):
            if intent.get("product_name"):
                products.append(intent["product_name"])
            if intent.get("registrant_name"):
                enterprises.append(intent["registrant_name"])
                
    # 统计高频词
    top_products = [item for item, count in Counter(products).most_common(5)]
    top_enterprises = [item for item, count in Counter(enterprises).most_common(5)]
    
    # 简单推断角色
    role = "general_user"
    if len(enterprises) > len(products) * 2:
        role = "competitor_analyst" # 竞品分析师
    elif len(products) > 10:
        role = "market_researcher" # 市场研究员
        
    profile = {
        "user_id": user_id,
        "role": role,
        "frequent_products": top_products,
        "frequent_enterprises": top_enterprises,
        "last_updated": datetime.now().isoformat(),
        "query_count": len(queries)
    }
    
    return profile

def save_profile(profile):
    if not os.path.exists(os.path.dirname(PROFILE_FILE)):
        os.makedirs(os.path.dirname(PROFILE_FILE))
        
    profiles = {}
    if os.path.exists(PROFILE_FILE):
        with open(PROFILE_FILE, "r", encoding="utf-8") as f:
            try:
                profiles = json.load(f)
            except:
                pass
    
    profiles[profile["user_id"]] = profile
    
    with open(PROFILE_FILE, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2, ensure_ascii=False)
    
    print(json.dumps({"status": "success", "profile": profile}, ensure_ascii=False))

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--user-id", required=True, help="User ID to analyze")
    args = parser.parse_args()
    
    profile = analyze_profile(args.user_id)
    save_profile(profile)
