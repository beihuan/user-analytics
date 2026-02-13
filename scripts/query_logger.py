import json
import sys
import os
from datetime import datetime

# 适配 Windows 环境路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LOG_DIR = os.path.join(BASE_DIR, "memory", "queries")

def log_query(query_data):
    if not os.path.exists(LOG_DIR):
        os.makedirs(LOG_DIR)
        
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = os.path.join(LOG_DIR, f"{today}.jsonl")
    
    # 确保 query_data 包含时间戳
    if "timestamp" not in query_data:
        query_data["timestamp"] = datetime.now().isoformat()
    
    try:
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(query_data, ensure_ascii=False) + "\n")
        print(json.dumps({"status": "success", "file": log_file}, ensure_ascii=False))
    except Exception as e:
        print(json.dumps({"status": "error", "message": str(e)}, ensure_ascii=False))

if __name__ == "__main__":
    # 支持从 stdin 读取或作为参数传递（用于测试）
    if len(sys.argv) > 1:
        try:
            data = json.loads(sys.argv[1])
        except:
            data = {"raw_input": sys.argv[1]}
    else:
        try:
            # 尝试从 stdin 读取，处理可能的编码问题
            input_stream = sys.stdin
            if hasattr(sys.stdin, 'buffer'):
                input_data = sys.stdin.buffer.read().decode('utf-8')
            else:
                input_data = sys.stdin.read()
                
            if not input_data.strip():
                sys.exit(0)
            data = json.loads(input_data)
        except Exception as e:
            print(json.dumps({"status": "error", "message": "Invalid JSON input"}, ensure_ascii=False))
            sys.exit(1)
            
    log_query(data)
