#!/usr/bin/env python3
"""
文档结构优化脚本
调整学习文档的目录结构和内容组织
"""

import os
import argparse
import json
import shutil
from typing import Dict, List

class DocStructureOptimizer:
    def __init__(self, doc_dir: str, output_dir: str, structure_config: str = None):
        self.doc_dir = doc_dir
        self.output_dir = output_dir
        self.structure_config = structure_config
        self.config = {
            "categories": [
                {
                    "name": "基础知识",
                    "pattern": "*基础*",
                    "order": 1
                },
                {
                    "name": "核心模块",
                    "pattern": "*核心*",
                    "order": 2
                },
                {
                    "name": "API参考",
                    "pattern": "*API*",
                    "order": 3
                },
                {
                    "name": "高级主题",
                    "pattern": "*高级*",
                    "order": 4
                },
                {
                    "name": "示例代码",
                    "pattern": "*示例*",
                    "order": 5
                }
            ],
            "file_naming": "{index:02d}_{title}",
            "index_file": "README.md"
        }
    
    def optimize(self):
        """优化文档结构"""
        print(f"开始优化文档结构...")
        
        # 加载配置
        if self.structure_config:
            self._load_config()
        
        # 创建输出目录
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 收集所有文档文件
        doc_files = self._collect_doc_files()
        
        # 分类文档
        categorized_files = self._categorize_files(doc_files)
        
        # 生成优化后的目录结构
        self._generate_optimized_structure(categorized_files)
        
        # 生成新的索引文件
        self._generate_new_index(categorized_files)
        
        print(f"文档结构优化完成，输出到 {self.output_dir}")
    
    def _load_config(self):
        """加载配置文件"""
        with open(self.structure_config, 'r', encoding='utf-8') as f:
            self.config.update(json.load(f))
    
    def _collect_doc_files(self) -> List[str]:
        """收集所有文档文件"""
        doc_files = []
        guide_file = None
        
        for root, dirs, files in os.walk(self.doc_dir):
            for file in files:
                if file.endswith('.md'):
                    relative_path = os.path.relpath(os.path.join(root, file), self.doc_dir)
                    if file == '学习指南与项目概述.md':
                        guide_file = relative_path
                    else:
                        doc_files.append(relative_path)
        
        # 确保学习指南文件在列表开头
        if guide_file:
            doc_files.insert(0, guide_file)
        
        return doc_files
    
    def _categorize_files(self, doc_files: List[str]) -> Dict[str, List[str]]:
        """分类文档文件"""
        categorized = {}
        for category in self.config['categories']:
            categorized[category['name']] = []
        
        # 未分类的文件
        categorized['其他'] = []
        
        # 学习指南文件
        self.guide_file = None
        
        # 分类文件
        for doc_file in doc_files:
            file_name = os.path.basename(doc_file)
            
            # 特殊处理学习指南文件
            if file_name == '学习指南与项目概述.md':
                self.guide_file = doc_file
                continue
            
            categorized_flag = False
            
            for category in self.config['categories']:
                if category['pattern'].replace('*', '') in file_name:
                    categorized[category['name']].append(doc_file)
                    categorized_flag = True
                    break
            
            if not categorized_flag:
                categorized['其他'].append(doc_file)
        
        return categorized
    
    def _generate_optimized_structure(self, categorized_files: Dict[str, List[str]]):
        """生成优化后的目录结构"""
        # 首先处理学习指南文件
        if self.guide_file:
            src_path = os.path.join(self.doc_dir, self.guide_file)
            dst_path = os.path.join(self.output_dir, '学习指南与项目概述.md')
            shutil.copy2(src_path, dst_path)
            print(f"复制文件: {self.guide_file} → 学习指南与项目概述.md")
        
        # 按顺序处理分类
        sorted_categories = sorted(
            self.config['categories'],
            key=lambda x: x.get('order', 999)
        )
        
        category_index = 1
        
        # 处理每个分类
        for category in sorted_categories:
            category_name = category['name']
            files = categorized_files.get(category_name, [])
            
            if not files:
                continue
            
            # 创建分类目录
            category_dir = os.path.join(
                self.output_dir,
                f"{category_index:02d}_{category_name}"
            )
            os.makedirs(category_dir, exist_ok=True)
            
            # 复制并重命名文件
            for file_index, file_path in enumerate(files):
                src_path = os.path.join(self.doc_dir, file_path)
                file_name = os.path.basename(file_path)
                
                # 提取标题（去除数字前缀）
                title = file_name
                match = __import__('re').match(r'^\d+_', title)
                if match:
                    title = title[match.end():]
                
                # 生成新文件名
                new_file_name = self.config['file_naming'].format(
                    index=file_index,
                    title=title
                )
                
                dst_path = os.path.join(category_dir, new_file_name)
                
                # 复制文件
                shutil.copy2(src_path, dst_path)
                print(f"复制文件: {file_path} → {os.path.join(f"{category_index:02d}_{category_name}", new_file_name)}")
            
            category_index += 1
        
        # 处理未分类的文件
        if categorized_files.get('其他'):
            other_dir = os.path.join(self.output_dir, f"{category_index:02d}_其他")
            os.makedirs(other_dir, exist_ok=True)
            
            for file_index, file_path in enumerate(categorized_files['其他']):
                src_path = os.path.join(self.doc_dir, file_path)
                file_name = os.path.basename(file_path)
                
                dst_path = os.path.join(other_dir, f"{file_index:02d}_{file_name}")
                shutil.copy2(src_path, dst_path)
                print(f"复制文件: {file_path} → {os.path.join(f"{category_index:02d}_其他", f"{file_index:02d}_{file_name}")}")
    
    def _generate_new_index(self, categorized_files: Dict[str, List[str]]):
        """生成新的索引文件"""
        content = "# 文档目录索引\n\n"
        
        # 添加学习指南
        if self.guide_file:
            content += "## 1. 学习指南\n"
            content += "- [学习指南与项目概述](学习指南与项目概述.md)\n\n"
        
        # 按顺序处理分类
        sorted_categories = sorted(
            self.config['categories'],
            key=lambda x: x.get('order', 999)
        )
        
        category_index = 2  # 从2开始，因为1是学习指南
        
        # 添加每个分类
        for category in sorted_categories:
            category_name = category['name']
            files = categorized_files.get(category_name, [])
            
            if not files:
                continue
            
            content += f"## {category_index}. {category_name}\n"
            
            for file_index, file_path in enumerate(files):
                file_name = os.path.basename(file_path)
                # 提取标题
                title = file_name
                match = __import__('re').match(r'^\d+_', title)
                if match:
                    title = title[match.end():]
                title = title.replace('.md', '')
                
                content += f"- [{title}]({category_index-1:02d}_{category_name}/{file_index:02d}_{file_name})\n"
            
            content += "\n"
            category_index += 1
        
        # 添加未分类的文件
        if categorized_files.get('其他'):
            content += f"## {category_index}. 其他\n"
            
            for file_index, file_path in enumerate(categorized_files['其他']):
                file_name = os.path.basename(file_path)
                title = file_name.replace('.md', '')
                
                content += f"- [{title}]({category_index-1:02d}_其他/{file_index:02d}_{file_name})\n"
            
            content += "\n"
        
        # 保存索引文件
        index_path = os.path.join(self.output_dir, self.config['index_file'])
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"生成索引文件: {index_path}")

def main():
    parser = argparse.ArgumentParser(description='文档结构优化工具')
    parser.add_argument('--doc-dir', required=True, help='文档目录路径')
    parser.add_argument('--output-dir', required=True, help='优化后的文档目录')
    parser.add_argument('--structure', help='目录结构配置文件')
    
    args = parser.parse_args()
    
    optimizer = DocStructureOptimizer(args.doc_dir, args.output_dir, args.structure)
    optimizer.optimize()

if __name__ == '__main__':
    main()