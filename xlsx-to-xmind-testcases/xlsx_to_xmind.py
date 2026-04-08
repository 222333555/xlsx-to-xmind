#!/usr/bin/env python3
"""
xlsx-to-xmind-testcases
Convert Excel test cases to XMind format
"""

import os
import re
import sys
import argparse
from pathlib import Path

try:
    import pandas as pd
    import xmind
except ImportError:
    print("Error: Required packages not installed.")
    print("Run: pip install pandas openpyxl xmind")
    sys.exit(1)


def extract_project_name(prompt: str) -> str:
    """Extract project name from user prompt."""
    patterns = [
        r'生成(.+?)的[X|x][M|m]ind',
        r'生成(.+?)测试用例',
        r'(.+?)项目测试用例',
        r'帮我生成(.+?)的',
    ]
    for pattern in patterns:
        match = re.search(pattern, prompt)
        if match:
            return f"{match.group(1)}测试用例"
    return "测试用例"


def load_test_cases(xlsx_path: str) -> pd.DataFrame:
    """Load test cases from XLSX file."""
    df = pd.read_excel(xlsx_path)
    
    required_columns = ['所属模块', '用例名称', '用例步骤', '预期结果']
    missing = [col for col in required_columns if col not in df.columns]
    
    if missing:
        print(f"Warning: Missing columns: {missing}")
        print(f"Available columns: {list(df.columns)}")
    
    return df


def find_or_create_topic(parent_topic, title: str):
    """Find existing topic or create new one."""
    # Check if topic already exists
    existing = parent_topic.getSubTopics()
    if existing:
        for topic in existing:
            if topic.getTitle() == title:
                return topic
    
    # Create new topic
    new_topic = parent_topic.addSubTopic()
    new_topic.setTitle(title)
    return new_topic


def create_xmind(output_path: str, root_title: str, df: pd.DataFrame):
    """Create XMind file from test cases DataFrame."""
    # Remove existing file
    if os.path.exists(output_path):
        os.remove(output_path)
    
    # Create new workbook
    wb = xmind.load(output_path)
    
    # Get primary sheet
    sheet = wb.getPrimarySheet()
    sheet.setTitle("测试用例")
    
    # Get root topic
    root_topic = sheet.getRootTopic()
    root_topic.setTitle(root_title)
    
    # Group by module
    module_groups = {}
    for _, row in df.iterrows():
        module = str(row.get('所属模块', '')).strip()
        if module and module != 'nan':
            if module not in module_groups:
                module_groups[module] = []
            module_groups[module].append(row)
    
    # Build module hierarchy and add topics
    for module_path, cases in module_groups.items():
        module_parts = [p.strip() for p in module_path.split('/') if p.strip()]
        
        # Navigate/create path to the deepest module
        current_topic = root_topic
        
        for part in module_parts:
            current_topic = find_or_create_topic(current_topic, part)
        
        # Add test cases under the last module part
        for case in cases:
            case_name = str(case.get('用例名称', '')).strip()
            steps = str(case.get('用例步骤', '')).strip()
            expected = str(case.get('预期结果', '')).strip()
            
            if case_name and case_name != 'nan':
                # Create case topic
                case_topic = find_or_create_topic(current_topic, case_name)
                
                # Add steps as child
                if steps and steps != 'nan':
                    steps_topic = find_or_create_topic(case_topic, steps)
                    
                    # Add expected result as child of steps
                    if expected and expected != 'nan':
                        result_topic = find_or_create_topic(steps_topic, expected)
                elif expected and expected != 'nan':
                    # If no steps, add expected result directly
                    result_topic = find_or_create_topic(case_topic, expected)
    
    # Save workbook
    xmind.save(wb, output_path)
    print(f"XMind file saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(description='Convert Excel test cases to XMind format')
    parser.add_argument('xlsx_path', help='Path to the XLSX file')
    parser.add_argument('--output', '-o', help='Output XMind file path')
    parser.add_argument('--prompt', '-p', help='User prompt for project name extraction')
    
    args = parser.parse_args()
    
    if not os.path.exists(args.xlsx_path):
        print(f"Error: File not found: {args.xlsx_path}")
        sys.exit(1)
    
    # Extract project name
    project_name = extract_project_name(args.prompt or "") if args.prompt else "测试用例"
    print(f"Project name: {project_name}")
    
    # Load data
    print(f"Loading: {args.xlsx_path}")
    df = load_test_cases(args.xlsx_path)
    print(f"Loaded {len(df)} test cases")
    
    # Determine output path
    if args.output:
        output_path = args.output
    else:
        input_name = Path(args.xlsx_path).stem
        output_path = f"{input_name}.xmind"
    
    # Create XMind
    create_xmind(output_path, project_name, df)
    print("Done!")


if __name__ == '__main__':
    main()