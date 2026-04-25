#!/usr/bin/env python3
"""
代码分析脚本
用于分析代码文件结构、依赖关系和核心功能
支持 C/C++、Python、Java、Go、Rust 等多种编程语言
"""

import os
import argparse
import json
import re
from typing import Dict, List, Any, Optional


class CodeAnalyzer:
    SUPPORTED_LANGUAGES = ['c++', 'cpp', 'python', 'java', 'go', 'rust', 'javascript', 'typescript']

    def __init__(self, source_dir: str, language: str):
        self.source_dir = source_dir
        self.language = self._normalize_language(language)
        self.analysis_result = {
            "project": {
                "name": os.path.basename(source_dir),
                "path": source_dir,
                "language": self.language
            },
            "modules": [],
            "files": [],
            "dependencies": [],
            "core_functions": []
        }

    def _normalize_language(self, language: str) -> str:
        """规范化语言名称"""
        lang_map = {
            'c++': 'cpp', 'c': 'cpp',
            'py': 'python',
            'js': 'javascript',
            'ts': 'typescript'
        }
        return lang_map.get(language.lower(), language.lower())

    def analyze(self) -> Dict[str, Any]:
        """执行代码分析"""
        print(f"开始分析 {self.source_dir} (语言: {self.language})...")

        for root, dirs, files in os.walk(self.source_dir):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ['build', 'out', 'bin', 'obj', 'node_modules', 'target', 'dist', '__pycache__']]

            for file in files:
                if self._is_source_file(file):
                    file_path = os.path.join(root, file)
                    self._analyze_file(file_path)

        self._analyze_dependencies()
        self._extract_core_functions()

        print(f"分析完成，找到 {len(self.analysis_result['files'])} 个源文件")
        return self.analysis_result

    def _is_source_file(self, file: str) -> bool:
        """判断是否为源文件"""
        lang_extensions = {
            'cpp': ['.cpp', '.h', '.hpp', '.cc', '.cxx', '.c', '.h++'],
            'python': ['.py'],
            'java': ['.java'],
            'go': ['.go'],
            'rust': ['.rs'],
            'javascript': ['.js', '.jsx', '.mjs'],
            'typescript': ['.ts', '.tsx']
        }
        extensions = lang_extensions.get(self.language, [])
        return any(file.endswith(ext) for ext in extensions)

    def _analyze_file(self, file_path: str):
        """分析单个文件"""
        relative_path = os.path.relpath(file_path, self.source_dir)

        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            print(f"无法读取文件 {file_path}: {e}")
            return

        file_info = {
            "path": relative_path,
            "size": os.path.getsize(file_path),
            "functions": [],
            "classes": [],
            "imports": [],
            "exports": []
        }

        analyzer_map = {
            'cpp': self._analyze_cpp_file,
            'python': self._analyze_python_file,
            'java': self._analyze_java_file,
            'go': self._analyze_go_file,
            'rust': self._analyze_rust_file,
            'javascript': self._analyze_js_file,
            'typescript': self._analyze_ts_file
        }

        analyzer = analyzer_map.get(self.language)
        if analyzer:
            analyzer(content, file_info)

        self.analysis_result['files'].append(file_info)

    def _analyze_cpp_file(self, content: str, file_info: Dict[str, Any]):
        """分析C++文件"""
        includes = re.findall(r'#include\s+["<]([^>"]+)[">]', content)
        file_info['imports'] = includes

        classes = re.findall(r'class\s+([\w_]+)\s*[\{:]', content)
        file_info['classes'] = classes

        functions = re.findall(r'\b[\w_]+\s+[\w_]+\s*\([^\)]*\)\s*[;{]', content)
        file_info['functions'] = [f.strip()[:80] for f in functions[:15]]

    def _analyze_python_file(self, content: str, file_info: Dict[str, Any]):
        """分析Python文件"""
        imports = re.findall(r'^\s*(from\s+[\w.]+\s+import|import\s+[\w.]+)', content, re.MULTILINE)
        file_info['imports'] = [i.strip() for i in imports]

        classes = re.findall(r'^\s*class\s+([\w_]+)', content, re.MULTILINE)
        file_info['classes'] = classes

        functions = re.findall(r'^\s*def\s+([\w_]+)\s*\(', content, re.MULTILINE)
        file_info['functions'] = functions

    def _analyze_java_file(self, content: str, file_info: Dict[str, Any]):
        """分析Java文件"""
        imports = re.findall(r'^\s*import\s+([\w.]+);', content, re.MULTILINE)
        file_info['imports'] = imports

        classes = re.findall(r'(?:public|private|protected)?\s*class\s+([\w_]+)', content)
        file_info['classes'] = classes

        methods = re.findall(r'(?:public|private|protected)?\s*(?:static)?\s*\w+\s+([\w_]+)\s*\([^\)]*\)', content)
        file_info['functions'] = [m for m in methods if m not in ['if', 'while', 'for', 'switch', 'catch']]

    def _analyze_go_file(self, content: str, file_info: Dict[str, Any]):
        """分析Go文件"""
        imports = re.findall(r'import\s+(?:\(\s*([\w\"./]+)\s*\)|"([\w./]+)")', content)
        flat_imports = []
        for imp in imports:
            flat_imports.extend([i for i in imp if i])
        file_info['imports'] = flat_imports

        structs = re.findall(r'type\s+(\w+)\s+struct', content)
        file_info['classes'] = structs

        functions = re.findall(r'func\s+(?:\(\w+\s+\*?\w+\))?\s*(\w+)\s*\(', content)
        file_info['functions'] = functions

    def _analyze_rust_file(self, content: str, file_info: Dict[str, Any]):
        """分析Rust文件"""
        imports = re.findall(r'use\s+([\w:]+)', content)
        file_info['imports'] = imports

        structs = re.findall(r'struct\s+([\w_]+)', content)
        file_info['classes'] = structs

        impls = re.findall(r'impl\s+(?:\w+\s+for\s+)?(\w+)', content)
        file_info['classes'].extend(impls)

        functions = re.findall(r'fn\s+([\w_]+)\s*\(', content)
        file_info['functions'] = functions

    def _analyze_js_file(self, content: str, file_info: Dict[str, Any]):
        """分析JavaScript文件"""
        imports = re.findall(r'(?:import|require)\s*\(?[\'"]([^\'"]+)[\'"]', content)
        file_info['imports'] = imports

        classes = re.findall(r'class\s+(\w+)', content)
        file_info['classes'] = classes

        functions = re.findall(r'(?:function|const\s+\w+\s*=|let\s+\w+\s*=)\s*(?:async\s+)?function\s+([\w]+)', content)
        file_info['functions'] = functions

    def _analyze_ts_file(self, content: str, file_info: Dict[str, Any]):
        """分析TypeScript文件"""
        imports = re.findall(r'(?:import|from)\s+[\'"]([^\'"]+)[\'"]', content)
        file_info['imports'] = imports

        classes = re.findall(r'class\s+(\w+)', content)
        interfaces = re.findall(r'interface\s+(\w+)', content)
        file_info['classes'] = classes + interfaces

        functions = re.findall(r'(?:function|const\s+\w+\s*=|let\s+\w+\s*=)\s*(?:async\s+)?function\s+([\w]+)', content)
        file_info['functions'] = functions

    def _analyze_dependencies(self):
        """分析依赖关系"""
        seen = set()
        for file_info in self.analysis_result['files']:
            for imp in file_info['imports']:
                dep_key = f"{file_info['path']}->{imp}"
                if dep_key not in seen:
                    seen.add(dep_key)
                    self.analysis_result['dependencies'].append({
                        "from": file_info['path'],
                        "to": imp
                    })

    def _extract_core_functions(self):
        """提取核心功能"""
        main_patterns = {
            'cpp': ['main', 'Main', 'MainClass'],
            'python': ['main', '__main__'],
            'java': ['main', 'Main', 'Application'],
            'go': ['main', 'Main', 'Init'],
            'rust': ['main', 'run', 'app_main'],
            'javascript': ['main', 'app', 'start', 'init'],
            'typescript': ['main', 'app', 'start', 'init']
        }

        patterns = main_patterns.get(self.language, ['main'])

        for file_info in self.analysis_result['files']:
            for func in file_info.get('functions', []):
                if any(p.lower() in func.lower() for p in patterns):
                    self.analysis_result['core_functions'].append({
                        "file": file_info['path'],
                        "function": func,
                        "type": "entry_point" if func.lower() == 'main' else "core_function"
                    })


def main():
    parser = argparse.ArgumentParser(description='代码分析工具')
    parser.add_argument('--source-dir', required=True, help='源码目录路径')
    parser.add_argument('--language', default='cpp',
                        choices=CodeAnalyzer.SUPPORTED_LANGUAGES,
                        help='编程语言 (cpp/python/java/go/rust/javascript/typescript)')
    parser.add_argument('--output', default='analysis.json', help='分析结果输出文件')

    args = parser.parse_args()

    analyzer = CodeAnalyzer(args.source_dir, args.language)
    result = analyzer.analyze()

    with open(args.output, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(f"分析结果已保存到 {args.output}")


if __name__ == '__main__':
    main()