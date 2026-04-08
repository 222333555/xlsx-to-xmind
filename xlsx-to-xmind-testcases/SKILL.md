# Skill: xlsx-to-xmind-testcases

## Description
This skill converts Excel test cases into XMind format. It reads an XLSX file containing test case data and generates an XMind file with a hierarchical structure.

## When to Use This Skill
Use this skill when:
- User asks to convert test cases from Excel to XMind
- User wants to generate XMind from test case files
- User provides an XLSX file with test case structure

## Input Requirements

### From User Prompt
- **Project Name**: Extracted from the prompt (e.g., "XX project test cases" → root node "XX project test cases")

### XLSX File Structure
The input XLSX file must contain these columns:
| Column | Description |
|--------|-------------|
| 所属模块 | Module path, multi-level separated by `/` |
| 用例名称 | Test case title |
| 用例步骤 | Steps to execute (merged into one node) |
| 预期结果 | Expected result after executing steps |

## Output
An `.xmind` file containing:
- **Root Node**: Project name + "测试用例" (extracted from prompt)
- **Module Nodes**: Split by `/` into multi-level nodes
- **Case Nodes**: Test case names as children of module nodes
- **Step Node**: Merged steps as children of case nodes
- **Result Node**: Expected result as child of step node

## Example Output Structure
```
华为云桌面集成项目测试用例
└─ 隐藏配置中心
 ├─ 验证启动插件之后侧边栏登出入口、个人中心等被隐藏，不可展开
 │ └─ 1. 启用「集成华为云研发桌面」插件；2. 查看系统侧边栏并尝试展开
 │ └─ 侧边栏完全隐藏，无展开入口，登出入口、个人中心等内容均不可见
 └─ 插件停用操作成功，相关集成功能失效，系统侧边栏恢复正常展示
 │ └─ 1. 停用已启用的插件；2. 查看系统侧边栏展示状态
 │ └─ 插件集成功能失效，侧边栏正常展示，原有内容可正常访问
```

## Usage
User should provide:
1. Project name (extracted from prompt or explicitly stated)
2. Path to the XLSX file

Example prompt:
"生成华为云桌面项目的XMind格式测试用例，文件在 C:\testcases\用例.xlsx"

### CLI Usage
```bash
python xlsx_to_xmind.py <xlsx_file> -p "生成XX项目的XMind格式测试用例" -o output.xmind
```

### As a Skill
This skill can be invoked directly in OpenClaw with the following prompt format:

"将 [文件路径] 转换为 XMind 格式，根节点标题为 [项目名]测试用例"

For example:
"将 C:\testcases\用例.xlsx 转换为 XMind 格式，根节点标题为华为云桌面项目测试用例"

## Implementation Notes
- Use `pandas` to read XLSX files
- Use `xmind` library to create XMind files
- Split module paths by `/` to create hierarchical structure
- Merge multiple steps into a single node (join with `；`)
- Do not include field names like "用例步骤" or "预期结果" in the output