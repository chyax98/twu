#!/usr/bin/env python3
"""
验证 issues.json 格式的脚本
"""
import json
import sys
import argparse
from pathlib import Path

def validate_issues(file_path: Path):
    if not file_path.exists():
        print(f"❌ 文件不存在: {file_path}")
        sys.exit(1)

    try:
        content = file_path.read_text(encoding='utf-8')
        issues = json.loads(content)
        
        if not isinstance(issues, list):
            print(f"❌ 根节点必须是数组")
            sys.exit(1)
            
        required_fields = ["id", "type", "severity", "quote", "question", "hint"]
        
        for idx, issue in enumerate(issues):
            if not isinstance(issue, dict):
                print(f"❌ 第 {idx+1} 个问题格式错误 (必须是对象)")
                sys.exit(1)
                
            for field in required_fields:
                if field not in issue:
                    print(f"❌ 第 {idx+1} 个问题缺少必填字段: {field}")
                    sys.exit(1)
                    
            # 验证 severity
            if issue.get("severity") not in ["high", "medium", "low"]:
                 print(f"❌ 第 {idx+1} 个问题 severity 必须是 high/medium/low，当前值: {issue.get('severity')}")
                 sys.exit(1)

        print(f"✅ 验证通过: 共 {len(issues)} 个问题")
        sys.exit(0)

    except json.JSONDecodeError as e:
        print(f"❌ JSON 语法错误: {e}")
        # 尝试输出具体的错误片段
        lines = content.splitlines()
        if e.lineno <= len(lines):
            print(f"   错误行内容: {lines[e.lineno-1].strip()}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        sys.exit(1)

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file", help="issues.json path")
    args = parser.parse_args()
    
    validate_issues(Path(args.file))
