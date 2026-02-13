import os
import sys
import json
import subprocess
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SCRIPTS_DIR = os.path.join(BASE_DIR, "scripts")

def run_script(script_name, args=None, stdin_data=None):
    cmd = [sys.executable, os.path.join(SCRIPTS_DIR, script_name)]
    if args:
        cmd.extend(args)
        
    print(f"Running {script_name}...")
    try:
        if stdin_data:
            process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stdout, stderr = process.communicate(input=stdin_data.encode('utf-8'))
        else:
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            stdout, stderr = process.communicate()
            
        if process.returncode != 0:
            print(f"Error: {stderr.decode('utf-8')}")
            return None
        return stdout.decode('utf-8').strip()
    except Exception as e:
        print(f"Exception: {e}")
        return None

def test_flow():
    user_id = "test_user_001"
    
    # 1. 模拟记录 5 次查询
    # 3次查“迈瑞”，2次查“超声” -> 应该是 "market_researcher" 或 "general"
    # 如果要触发 "competitor_analyst"，需要企业查询远多于产品查询
    
    queries = [
        {"user_id": user_id, "intent": {"registrant_name": "迈瑞医疗"}, "timestamp": "2023-10-01T10:00:00"},
        {"user_id": user_id, "intent": {"registrant_name": "GE医疗"}, "timestamp": "2023-10-01T10:05:00"},
        {"user_id": user_id, "intent": {"registrant_name": "联影医疗"}, "timestamp": "2023-10-01T10:10:00"},
        {"user_id": user_id, "intent": {"product_name": "CT"}, "timestamp": "2023-10-01T10:15:00"},
        {"user_id": user_id, "intent": {"registrant_name": "西门子医疗"}, "timestamp": "2023-10-01T10:20:00"}
    ]
    
    print("--- Step 1: Logging Queries ---")
    for q in queries:
        run_script("query_logger.py", stdin_data=json.dumps(q))
        
    # 2. 分析画像
    print("\n--- Step 2: Analyzing Profile ---")
    run_script("profile_analyzer.py", args=["--user-id", user_id])
    
    # 验证画像文件
    profile_path = os.path.join(BASE_DIR, "..", "memory", "analytics", "user_profiles.json")
    if os.path.exists(profile_path):
        with open(profile_path, 'r', encoding='utf-8') as f:
            profiles = json.load(f)
            print(f"Profile Generated: {json.dumps(profiles.get(user_id), ensure_ascii=False, indent=2)}")
    else:
        print("Error: Profile file not found!")
        
    # 3. 获取推荐
    print("\n--- Step 3: Getting Recommendations ---")
    # 假设当前在查 "MRI"
    current_intent = json.dumps({"product_name": "MRI"})
    recs = run_script("recommender.py", args=["--user-id", user_id, "--current-intent", current_intent])
    print(f"Recommendations: {recs}")

if __name__ == "__main__":
    test_flow()
