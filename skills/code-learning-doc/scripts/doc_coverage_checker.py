#!/usr/bin/env python3
"""
文档覆盖率检查脚本
验证学习文档对源码的覆盖情况
"""

import os
import argparse
import re
from typing import Dict, List, Set

class DocCoverageChecker:
    def __init__(self, source_dir: str, doc_dir: str):
        self.source_dir = source_dir
        self.doc_dir = doc_dir
        self.source_files = set()
        self.documented_files = set()
        self.coverage_result = {
            "total_files": 0,
            "documented_files": 0,
            "coverage_rate": 0.0,
            "missing_files": [],
            "extra_files": []
        }
    
    def check_coverage(self) -> Dict:
        """检查文档覆盖率"""
        print(f"开始检查文档覆盖率...")
        
        # 收集源码文件
        self._collect_source_files()
        
        # 收集已文档化的文件
        self._collect_documented_files()
        
        # 计算覆盖率
        self._calculate_coverage()
        
        print(f"覆盖率检查完成: {self.coverage_result['coverage_rate']:.2f}%")
        return self.coverage_result
    
    def _collect_source_files(self):
        """收集源码文件"""
        for root, dirs, files in os.walk(self.source_dir):
            # 过滤掉不需要分析的目录
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['build', 'out', 'bin', 'obj']]
            
            for file in files:
                if self._is_source_file(file):
                    relative_path = os.path.relpath(os.path.join(root, file), self.source_dir)
                    self.source_files.add(relative_path)
        
        self.coverage_result['total_files'] = len(self.source_files)
    
    def _is_source_file(self, file: str) -> bool:
        """判断是否为源文件"""
        return file.endswith(('.cpp', '.h', '.hpp', '.cc', '.cxx', '.py'))
    
    def _collect_documented_files(self):
        """收集已文档化的文件"""
        for root, dirs, files in os.walk(self.doc_dir):
            for file in files:
                if file.endswith('.md'):
                    file_path = os.path.join(root, file)
                    self._extract_documented_files(file_path)
    
    def _extract_documented_files(self, doc_file: str):
        """从文档中提取已记录的文件"""
        try:
            with open(doc_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"无法读取文档文件 {doc_file}: {e}")
            return
        
        # 提取文件路径
        # 匹配常见的文件路径模式
        patterns = [
            r'文件路径:\s*([^\n]+)',
            r'\b([\w\/\\]+\.(cpp|h|hpp|cc|cxx|py))\b',
            r'\[([\w\/\\]+\.(cpp|h|hpp|cc|cxx|py))\]'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if isinstance(match, tuple):
                    file_path = match[0]
                else:
                    file_path = match
                
                # 规范化文件路径
                file_path = file_path.replace('\\', '/')
                if file_path:
                    self.documented_files.add(file_path)
    
    def _calculate_coverage(self):
        """计算覆盖率"""
        # 计算已文档化的文件数
        documented_count = 0
        missing_files = []
        
        for source_file in self.source_files:
            if source_file in self.documented_files:
                documented_count += 1
            else:
                missing_files.append(source_file)
        
        self.coverage_result['documented_files'] = documented_count
        self.coverage_result['missing_files'] = missing_files
        
        # 计算覆盖率
        if self.coverage_result['total_files'] > 0:
            self.coverage_result['coverage_rate'] = (
                documented_count / self.coverage_result['total_files'] * 100
            )
        
        # 找出额外的文件（文档中提到但源码中不存在的）
        extra_files = []
        for doc_file in self.documented_files:
            if doc_file not in self.source_files:
                extra_files.append(doc_file)
        
        self.coverage_result['extra_files'] = extra_files
    
    def generate_report(self, output_file: str):
        """生成覆盖率报告"""
        coverage = self.check_coverage()
        
        # 检查是否包含学习指南与项目概述.md
        has_guide = os.path.exists(os.path.join(self.doc_dir, '学习指南与项目概述.md'))
        
        content = f"""# 文档覆盖率报告

## 基本信息
- **源码目录**: {self.source_dir}
- **文档目录**: {self.doc_dir}
- **总文件数**: {coverage['total_files']}
- **已文档化文件数**: {coverage['documented_files']}
- **覆盖率**: {coverage['coverage_rate']:.2f}%
- **是否包含学习指南**: {'是' if has_guide else '否'}

## 未文档化的文件

"""
        
        if coverage['missing_files']:
            for file in coverage['missing_files']:
                content += f"- {file}\n"
        else:
            content += "- 所有文件都已文档化\n"
        
        content += "\n## 额外的文件（文档中提到但源码中不存在）\n\n"
        
        if coverage['extra_files']:
            for file in coverage['extra_files']:
                content += f"- {file}\n"
        else:
            content += "- 无额外文件\n"
        
        content += "\n## 文档结构检查\n\n"
        
        if has_guide:
            content += "- ✅ 包含学习指南与项目概述.md\n"
        else:
            content += "- ❌ 缺少学习指南与项目概述.md\n"
        
        # 检查目录结构
        doc_files = []
        for root, dirs, files in os.walk(self.doc_dir):
            for file in files:
                if file.endswith('.md'):
                    doc_files.append(os.path.relpath(os.path.join(root, file), self.doc_dir))
        
        content += f"- 文档文件总数: {len(doc_files)}\n"
        
        content += "\n## 改进建议\n\n"
        
        if coverage['coverage_rate'] < 100:
            content += f"1. 为 {len(coverage['missing_files'])} 个未文档化的文件创建文档\n"
            content += "2. 检查文档中提到的额外文件是否需要更新\n"
            content += "3. 确保文档内容与源码保持同步\n"
        else:
            content += "1. 保持文档与源码的同步更新\n"
            content += "2. 定期检查文档的准确性和完整性\n"
        
        if not has_guide:
            content += "3. 创建学习指南与项目概述.md文档，参考标准模板\n"
        
        content += "\n## 覆盖率详情\n\n"
        content += f"- 源码文件数: {coverage['total_files']}\n"
        content += f"- 已文档化文件数: {coverage['documented_files']}\n"
        content += f"- 未文档化文件数: {len(coverage['missing_files'])}\n"
        content += f"- 覆盖率: {coverage['coverage_rate']:.2f}%\n"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"覆盖率报告已生成: {output_file}")

def main():
    parser = argparse.ArgumentParser(description='文档覆盖率检查工具')
    parser.add_argument('--source-dir', required=True, help='源码目录路径')
    parser.add_argument('--doc-dir', required=True, help='文档目录路径')
    parser.add_argument('--output', default='coverage_report.md', help='覆盖率报告输出文件')
    
    args = parser.parse_args()
    
    checker = DocCoverageChecker(args.source_dir, args.doc_dir)
    checker.generate_report(args.output)

if __name__ == '__main__':
    main()