#!/usr/bin/env python3
"""
文档生成脚本
基于代码分析结果生成标准化学习文档
"""

import os
import argparse
import json
from typing import Dict, Any, Optional


class ConfigLoader:
    def __init__(self, config_dir: str):
        self.config_dir = config_dir
        self.library_descriptions = {}
        self.project_config = {}
        self._load_configs()

    def _load_configs(self):
        library_config_path = os.path.join(self.config_dir, 'library_descriptions.json')
        project_config_path = os.path.join(self.config_dir, 'project_config.json')

        if os.path.exists(library_config_path):
            with open(library_config_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.library_descriptions = data.get('libraries', {})
                self.include_patterns = data.get('include_patterns', {})

        if os.path.exists(project_config_path):
            with open(project_config_path, 'r', encoding='utf-8') as f:
                self.project_config = json.load(f)


class LibraryAnalyzer:
    def __init__(self, config_loader: ConfigLoader):
        self.config_loader = config_loader

    def extract_library_name(self, include_path: str) -> str:
        if not include_path:
            return ''
        include_path = include_path.strip().strip('"<>' )

        patterns = self.config_loader.include_patterns
        for pattern, lib_name in patterns.items():
            if include_path.startswith(pattern) or pattern in include_path.lower():
                return lib_name
        return ''

    def analyze_dependencies(self, dependencies: list) -> Dict[str, Dict]:
        libraries = {}
        for dep in dependencies:
            lib_name = self.extract_library_name(dep.get('to', ''))
            if lib_name:
                if lib_name not in libraries:
                    libraries[lib_name] = {
                        'name': lib_name,
                        'usage_count': 0,
                        'include_paths': [],
                        **self.config_loader.library_descriptions.get(lib_name, {})
                    }
                libraries[lib_name]['usage_count'] += 1
                if dep.get('to'):
                    libraries[lib_name]['include_paths'].append(dep['to'])
        return libraries


class TemplateRenderer:
    def __init__(self, template_path: str):
        self.template_path = template_path
        self.template_content = ''
        if os.path.exists(template_path):
            with open(template_path, 'r', encoding='utf-8') as f:
                self.template_content = f.read()

    def render(self, variables: Dict[str, str]) -> str:
        content = self.template_content
        for key, value in variables.items():
            content = content.replace(f'{{{{{key}}}}}', str(value))
        return content


class DocGenerator:
    def __init__(self, analysis_file: str, output_dir: str, config_dir: str = None, template: str = None):
        self.analysis_file = analysis_file
        self.output_dir = output_dir
        self.template = template
        self.analysis_data = {}

        if config_dir is None:
            config_dir = os.path.join(os.path.dirname(__file__), '..', 'config')
        self.config_loader = ConfigLoader(config_dir)
        self.library_analyzer = LibraryAnalyzer(self.config_loader)

    def generate(self):
        self._load_analysis_data()
        # 创建根目录：项目名+（概述）
        project_name = self.analysis_data['project']['name']
        root_output_dir = os.path.join(self.output_dir, f"{project_name}(概述)")
        os.makedirs(root_output_dir, exist_ok=True)
        self._generate_project_overview(root_output_dir)
        self._generate_module_docs(root_output_dir)
        self._generate_index(root_output_dir)
        print(f"文档生成完成，输出到 {root_output_dir}")

    def _load_analysis_data(self):
        with open(self.analysis_file, 'r', encoding='utf-8') as f:
            self.analysis_data = json.load(f)

    def _generate_project_overview(self, root_output_dir):
        project_name = self.analysis_data['project']['name']
        language = self.analysis_data['project']['language']
        files_count = len(self.analysis_data['files'])

        defaults = self.config_loader.project_config.get('project_defaults', {})

        # 从源码分析结果中提取架构信息
        architecture_info = self._analyze_architecture()

        variables = {
            'project_name': project_name,
            'project_description': self._extract_project_description(),
            'programming_language': language or defaults.get('programming_language', 'C++'),
            'platforms': self._detect_platforms(),
            'performance_features': self._extract_performance_features(),
            'protocol_support': self._detect_protocols(),
            'format_support': self._detect_formats(),
            'cross_platform': self._detect_cross_platform(),
            'architecture_design': self._extract_architecture_design(),
            'architecture_layers': str(architecture_info['layers']),
            'abstraction_layer': self._detect_abstraction_layer(),
            'extension_mechanism': self._detect_extension_mechanism(),
            'architecture_diagram': self._generate_architecture_diagram(architecture_info),
            'header_files': str(self._count_header_files()),
            'source_files': str(self._count_source_files()),
            'code_size': str(self._estimate_code_size()),
            'directory_structure': self._generate_directory_structure(),
            'beginner_learning_path': self._generate_learning_path('beginner'),
            'core_learning_path': self._generate_learning_path('core'),
            'protocol_learning_path': self._generate_learning_path('protocol'),
            'main_program_learning_path': self._generate_learning_path('main'),
            'global_managers': self._extract_global_managers(),
            'network_handles': self._extract_network_handles(),
            'config_structure': self._detect_config_structure(),
            'config_parameters': self._extract_config_parameters(),
            'document_index': self._generate_document_index(root_output_dir),
            'third_party_libraries': self._generate_third_party_libraries(),
            'development_date': self.config_loader.project_config.get('development_date', '未知'),
            'author': self.config_loader.project_config.get('author', '未知'),
            'contact': self.config_loader.project_config.get('contact', '未知'),
            'last_update': self.config_loader.project_config.get('last_update', '未知'),
        }

        template_path = self.template
        if not template_path:
            template_path = os.path.join(os.path.dirname(__file__), '..', 'templates', 'guide_template.md')

        if os.path.exists(template_path):
            renderer = TemplateRenderer(template_path)
            content = renderer.render(variables)
        else:
            content = self._generate_default_template(project_name, language, files_count, variables)

        output_path = os.path.join(root_output_dir, self.config_loader.project_config.get('guide_file', '学习指南与项目概述.md'))
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def _analyze_architecture(self) -> Dict[str, Any]:
        """从源码分析结果中提取架构层次信息"""
        files = self.analysis_data.get('files', [])
        
        # 分析目录结构来确定架构层次
        directories = set()
        for file_info in files:
            dir_path = os.path.dirname(file_info['path'])
            if dir_path:
                directories.add(dir_path)
        
        # 根据目录层级确定架构层次数
        max_depth = 0
        for dir_path in directories:
            depth = dir_path.count(os.sep) + 1
            if depth > max_depth:
                max_depth = depth
        
        # 分析核心模块
        core_modules = set()
        for file_info in files:
            file_name = os.path.basename(file_info['path'])
            if any(keyword in file_name.lower() for keyword in ['main', 'core', 'manager', 'server', 'client']):
                core_modules.add(os.path.dirname(file_info['path']))
        
        return {
            'layers': max_depth + 1,  # 加上根目录
            'core_modules': list(core_modules),
            'total_files': len(files)
        }

    def _extract_project_description(self) -> str:
        """从源码分析结果中提取项目描述"""
        # 检查是否有README或说明文件
        for file_info in self.analysis_data.get('files', []):
            file_name = os.path.basename(file_info['path']).lower()
            if file_name in ['readme.md', 'readme.txt', 'readme', 'changelog.md']:
                return "基于源码分析的项目"
        
        # 根据文件内容推断
        for file_info in self.analysis_data.get('files', []):
            if 'main' in file_info['path'].lower():
                return f"{self.analysis_data['project']['name']} 项目"
        
        return "基于源码分析的项目"

    def _detect_platforms(self) -> str:
        """检测项目支持的平台"""
        files = self.analysis_data.get('files', [])
        platforms = set()
        
        for file_info in files:
            content = self._read_file_content(file_info['path'])
            if content:
                if 'windows.h' in content or 'WINDOWS' in content:
                    platforms.add('Windows')
                if 'linux' in content.lower() or 'unix' in content.lower():
                    platforms.add('Linux')
                if 'macos' in content.lower() or 'darwin' in content.lower():
                    platforms.add('macOS')
                if 'android' in content.lower():
                    platforms.add('Android')
                if 'ios' in content.lower():
                    platforms.add('iOS')
        
        if not platforms:
            return "跨平台"
        return '、'.join(platforms)

    def _extract_performance_features(self) -> str:
        """提取性能特性"""
        files = self.analysis_data.get('files', [])
        features = []
        
        for file_info in files:
            content = self._read_file_content(file_info['path'])
            if content:
                if 'thread' in content.lower() or '并发' in content:
                    features.append('多线程')
                if 'cache' in content.lower() or '缓存' in content:
                    features.append('缓存优化')
                if 'async' in content.lower() or '异步' in content:
                    features.append('异步处理')
        
        if not features:
            return "高效模块化设计"
        return '、'.join(features)

    def _detect_protocols(self) -> str:
        """检测支持的协议"""
        files = self.analysis_data.get('files', [])
        protocols = []
        
        protocol_keywords = {
            'http': 'HTTP',
            'https': 'HTTPS',
            'rtsp': 'RTSP',
            'rtmp': 'RTMP',
            'websocket': 'WebSocket',
            'mqtt': 'MQTT',
            'tcp': 'TCP',
            'udp': 'UDP',
            'grpc': 'gRPC',
            'rest': 'REST',
            'soap': 'SOAP'
        }
        
        for file_info in files:
            content = self._read_file_content(file_info['path']).lower()
            for keyword, protocol in protocol_keywords.items():
                if keyword in content and protocol not in protocols:
                    protocols.append(protocol)
        
        if not protocols:
            return "支持多种协议"
        return '、'.join(protocols)

    def _detect_formats(self) -> str:
        """检测支持的格式"""
        files = self.analysis_data.get('files', [])
        formats = []
        
        format_keywords = {
            'json': 'JSON',
            'xml': 'XML',
            'yaml': 'YAML',
            'csv': 'CSV',
            'binary': '二进制',
            'text': '文本'
        }
        
        for file_info in files:
            content = self._read_file_content(file_info['path']).lower()
            for keyword, format_name in format_keywords.items():
                if keyword in content and format_name not in formats:
                    formats.append(format_name)
        
        if not formats:
            return "支持多种数据格式"
        return '、'.join(formats)

    def _detect_cross_platform(self) -> str:
        """检测是否跨平台"""
        platforms = self._detect_platforms()
        if '、' in platforms:
            return "支持多平台运行"
        return f"支持{platforms}平台"

    def _extract_architecture_design(self) -> str:
        """提取架构设计描述"""
        files = self.analysis_data.get('files', [])
        
        # 分析目录结构和文件组织
        has_modules = any(os.sep in file['path'] for file in files)
        has_classes = any(len(file.get('classes', [])) > 0 for file in files)
        
        if has_modules and has_classes:
            return "模块化面向对象架构"
        elif has_modules:
            return "模块化架构"
        elif has_classes:
            return "面向对象架构"
        else:
            return "结构化架构"

    def _detect_abstraction_layer(self) -> str:
        """检测抽象层"""
        files = self.analysis_data.get('files', [])
        
        for file_info in files:
            content = self._read_file_content(file_info['path'])
            if content:
                if 'interface' in content.lower() or '抽象' in content:
                    return "接口抽象层"
                if 'abstract' in content.lower():
                    return "抽象基类"
        
        return "功能模块层"

    def _detect_extension_mechanism(self) -> str:
        """检测扩展机制"""
        files = self.analysis_data.get('files', [])
        
        for file_info in files:
            content = self._read_file_content(file_info['path'])
            if content:
                if 'plugin' in content.lower() or '插件' in content:
                    return "插件扩展"
                if 'module' in content.lower() or '模块' in content:
                    return "模块扩展"
        
        return "功能扩展"

    def _generate_architecture_diagram(self, architecture_info: Dict[str, Any]) -> str:
        """基于源码分析生成架构层次图"""
        layers = architecture_info['layers']
        core_modules = architecture_info['core_modules']
        
        diagram = []
        diagram.append('┌─────────────────────────────────────────┐')
        
        # 生成架构层次
        for i in range(layers, 0, -1):
            if i == layers:
                diagram.append('│           应用层/主程序            │')
            elif i == layers - 1:
                diagram.append('│         核心业务逻辑层          │')
            elif i == layers - 2:
                diagram.append('│         服务/模块层            │')
            elif i == 1:
                diagram.append('│          基础组件层            │')
            else:
                diagram.append(f'│         中间层 {i}            │')
        
        diagram.append('└─────────────────────────────────────────┘')
        
        # 添加核心模块信息
        if core_modules:
            diagram.append('')
            diagram.append('核心模块:')
            for module in core_modules[:3]:  # 只显示前3个核心模块
                diagram.append(f'- {module}')
            if len(core_modules) > 3:
                diagram.append(f'... 等{len(core_modules)}个核心模块')
        
        return '\n'.join(diagram)

    def _count_header_files(self) -> int:
        """统计头文件数量"""
        count = 0
        for file_info in self.analysis_data.get('files', []):
            if file_info['path'].endswith(('.h', '.hpp', '.hxx')):
                count += 1
        return count

    def _count_source_files(self) -> int:
        """统计源文件数量"""
        count = 0
        for file_info in self.analysis_data.get('files', []):
            if not file_info['path'].endswith(('.h', '.hpp', '.hxx')):
                count += 1
        return count

    def _estimate_code_size(self) -> int:
        """估算代码量"""
        total_size = 0
        for file_info in self.analysis_data.get('files', []):
            total_size += file_info.get('size', 0)
        # 按平均每行20字节估算
        return total_size // 20

    def _generate_directory_structure(self) -> str:
        """生成目录结构"""
        structure = []
        for file_info in self.analysis_data['files']:
            structure.append(file_info['path'])
        return '\n'.join(structure) if structure else '暂无目录结构信息'

    def _generate_learning_path(self, path_type: str) -> str:
        """生成学习路径"""
        files = self.analysis_data.get('files', [])
        
        if path_type == 'beginner':
            # 基础文件
            basic_files = [f for f in files if 'base' in f['path'].lower() or 'util' in f['path'].lower()]
            if basic_files:
                paths = [f"1. **基础组件** - {os.path.basename(f['path'])}" for f in basic_files[:3]]
                return '\n'.join(paths)
            return '1. **基础组件** - 理解核心组件实现\n2. **抽象接口** - 理解接口设计\n3. **数据结构** - 理解核心数据结构'
        
        elif path_type == 'core':
            # 核心文件
            core_files = [f for f in files if 'core' in f['path'].lower() or 'main' in f['path'].lower()]
            if core_files:
                paths = [f"1. **核心模块** - {os.path.basename(f['path'])}" for f in core_files[:2]]
                return '\n'.join(paths)
            return '1. **核心模块** - 理解核心业务逻辑\n2. **服务层** - 理解服务架构'
        
        elif path_type == 'protocol':
            # 协议相关文件
            protocol_files = [f for f in files if any(p in f['path'].lower() for p in ['protocol', 'http', 'rtsp', 'rtmp'])]
            if protocol_files:
                paths = [f"- {os.path.basename(f['path'])}" for f in protocol_files[:3]]
                return '协议实现学习顺序：\n' + '\n'.join(paths)
            return '根据需要选择学习顺序：\n- 主协议 → 协议相关文件\n- 其他协议 → 其他协议相关文件'
        
        elif path_type == 'main':
            # 主程序文件
            main_files = [f for f in files if 'main' in f['path'].lower()]
            if main_files:
                return f"- **主入口文件** - {os.path.basename(main_files[0]['path'])}"
            return '- **主入口文件** - 理解系统整体架构和流程'
        
        return ''

    def _extract_global_managers(self) -> str:
        """提取全局管理器"""
        files = self.analysis_data.get('files', [])
        managers = []
        
        for file_info in files:
            content = self._read_file_content(file_info['path'])
            if content:
                # 查找管理器相关的类或结构体
                for cls in file_info.get('classes', []):
                    if 'manager' in cls.lower() or '管理' in cls:
                        managers.append(cls)
        
        if managers:
            return '\n'.join([f'// {manager} 全局管理器' for manager in managers[:5]])
        return '// 全局管理器定义\n// 具体内容根据项目实际情况填写'

    def _extract_network_handles(self) -> str:
        """提取网络句柄"""
        files = self.analysis_data.get('files', [])
        
        for file_info in files:
            content = self._read_file_content(file_info['path'])
            if content:
                # 查找网络句柄定义
                import re
                matches = re.findall(r'typedef\s+\w+\s+(\w+)\s*;.*?(?:网络|handle|HANDLE)', content, re.DOTALL)
                if matches:
                    return f'typedef void* {matches[0]};  // 网络句柄类型'
        
        return 'typedef uint64_t NETHANDLE;  // 网络句柄类型'

    def _detect_config_structure(self) -> str:
        """检测配置结构体"""
        files = self.analysis_data.get('files', [])
        
        for file_info in files:
            content = self._read_file_content(file_info['path'])
            if content:
                # 查找配置相关的结构体
                import re
                matches = re.findall(r'(struct|class)\s+(\w+).*?(?:config|配置)', content, re.DOTALL)
                if matches:
                    return matches[0][1]
        
        return 'Config'

    def _extract_config_parameters(self) -> str:
        """提取配置参数"""
        files = self.analysis_data.get('files', [])
        parameters = []
        
        for file_info in files:
            content = self._read_file_content(file_info['path'])
            if content:
                # 查找配置参数
                import re
                matches = re.findall(r'(\w+)\s*[:=].*?(?://|#).*?(配置|参数)', content)
                for match in matches[:5]:  # 只取前5个
                    parameters.append(f'- {match[0]}')
        
        if parameters:
            return '\n'.join(parameters)
        return '- 配置项1\n- 配置项2\n- 配置项3'

    def _generate_document_index(self, root_output_dir) -> str:
        """生成文档索引"""
        index = ['| 学习指南与项目概述.md | 根目录 | 本文档 |']
        for item in os.listdir(root_output_dir):
            item_path = os.path.join(root_output_dir, item)
            if os.path.isdir(item_path) and item[0].isdigit():
                overview_file = os.path.join(item_path, '00_模块概述.md')
                if os.path.exists(overview_file):
                    module_name = item[3:] if len(item) > 3 else item
                    index.append(f"| {module_name}模块.md | 层级{item[:2]} | {module_name}模块详解 |")
        return '\n'.join(index)

    def _generate_third_party_libraries(self) -> str:
        """生成第三方库描述"""
        dependencies = self.analysis_data.get('dependencies', [])
        if not dependencies:
            return "- 暂无第三方库信息"

        libraries = self.library_analyzer.analyze_dependencies(dependencies)
        if not libraries:
            return "- 暂未识别到已知第三方库"

        content = []
        for lib_name, lib_info in sorted(libraries.items()):
            usage_paths = '\n'.join([f"- {path}" for path in lib_info.get('include_paths', [])[:5]])

            desc = lib_info.get('description', f'{lib_name}是本项目使用的第三方库组件。')
            platform = lib_info.get('platform', '跨平台（需根据具体库确认）')
            advantages = lib_info.get('advantages', '1. 功能满足项目需求\n2. 开源免费\n3. 社区支持良好').replace('\n', '<br>')
            modern_alt = lib_info.get('modern_alternatives', '根据具体库而定')
            replace_reason = lib_info.get('replace_reason', '如有更优替代方案，建议评估后替换。')
            resource_url = lib_info.get('resource_url', '#')

            content.append(f"""#### {lib_name}

| 属性 | 内容 |
|------|------|
| **使用原因** | {desc} |
| **跨平台** | {platform} |
| **优势特点** | {advantages} |
| **现代替代** | {modern_alt} |
| **替换理由** | {replace_reason} |
| **资源地址** | [{lib_name}]({resource_url}) |

**引用路径**（前5个）:
{usage_paths}
**引用次数**: {lib_info['usage_count']}""")

        return '\n\n'.join(content)

    def _read_file_content(self, relative_path: str) -> str:
        """读取文件内容"""
        # 注意：这里应该从源码目录读取，但由于我们没有源码目录信息，返回空字符串
        # 实际实现中应该根据需要调整
        return ''

    def _generate_default_template(self, project_name: str, language: str, files_count: int, variables: Dict) -> str:
        """生成默认模板"""
        return f"""# {project_name} 学习指南与项目概述

## 一、项目简介

{project_name}是一个{variables['project_description']}，采用{language}语言开发。

### 核心特性

- **高性能**：{variables['performance_features']}
- **多协议支持**：{variables['protocol_support']}
- **多格式支持**：{variables['format_support']}
- **跨平台**：{variables['cross_platform']}
- **架构设计**：{variables['architecture_design']}

## 二、项目架构

{project_name}采用{variables['architecture_layers']}层架构设计。

## 三、源码文件结构

- **文件数量**: {files_count}
- **详细结构**: 见下方

```
{variables['directory_structure']}
```

## 四、第三方依赖库

{variables['third_party_libraries']}

## 五、文档索引

{variables['document_index']}
"""

    def _generate_module_docs(self, root_output_dir):
        """生成模块文档"""
        modules = {}
        for file_info in self.analysis_data['files']:
            directory = os.path.dirname(file_info['path'])
            if directory not in modules:
                modules[directory] = []
            modules[directory].append(file_info)

        # 按目录层级排序，确保架构层次正确
        sorted_modules = sorted(modules.items(), key=lambda x: x[0].count(os.sep))

        for i, (module_name, files) in enumerate(sorted_modules):
            module_id = f"{i:02d}"  # 从00开始递增
            module_dir = os.path.join(root_output_dir, f"{module_id}_{module_name.replace('/', '_')}")
            os.makedirs(module_dir, exist_ok=True)
            self._generate_module_overview(module_dir, module_name, files)
            for j, file_info in enumerate(files):
                self._generate_file_doc(module_dir, f"{j:02d}", file_info)

    def _generate_module_overview(self, module_dir: str, module_name: str, files: list):
        """生成模块概述"""
        content = f"""# {module_name} 模块

## 模块概述

### 包含文件

"""
        for file_info in files:
            content += f"- {os.path.basename(file_info['path'])}\n"

        functions = []
        classes = []
        for file_info in files:
            functions.extend(file_info.get('functions', []))
            classes.extend(file_info.get('classes', []))

        if classes:
            content += "\n### 类定义\n"
            for cls in classes:
                content += f"- {cls}\n"

        if functions:
            content += "\n### 函数定义\n"
            for func in functions[:10]:
                content += f"- {func}\n"

        output_path = os.path.join(module_dir, '00_模块概述.md')
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def _generate_file_doc(self, module_dir: str, file_id: str, file_info: Dict[str, Any]):
        """生成文件分析文档"""
        file_name = os.path.basename(file_info['path'])
        content = f"""# {file_name} 详细分析

## 文件概述

- **文件路径**: {file_info['path']}
- **文件大小**: {file_info['size']} 字节

"""
        if file_info.get('imports'):
            content += "\n## 依赖关系\n"
            for imp in file_info['imports']:
                content += f"- {imp}\n"

        if file_info.get('classes'):
            content += "\n## 类定义\n"
            for cls in file_info['classes']:
                content += f"- {cls}\n"

        if file_info.get('functions'):
            content += "\n## 函数定义\n"
            for func in file_info['functions']:
                content += f"- {func}\n"

        output_path = os.path.join(module_dir, f"{file_id}_{file_name.replace('.', '_')}.md")
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def _generate_index(self, root_output_dir):
        """生成索引文件"""
        guide_file = self.config_loader.project_config.get('guide_file', '学习指南与项目概述.md')
        content = "# 文档目录索引\n\n"
        content += "## 1. 学习指南\n"
        content += f"- [学习指南与项目概述]({guide_file})\n\n"
        content += "## 2. 模块文档\n"

        for item in os.listdir(root_output_dir):
            item_path = os.path.join(root_output_dir, item)
            if os.path.isdir(item_path) and item[0].isdigit():
                content += f"- [{item[3:]}]({item}/00_模块概述.md)\n"

        index_file = self.config_loader.project_config.get('index_file', 'README.md')
        output_path = os.path.join(root_output_dir, index_file)
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)


def main():
    parser = argparse.ArgumentParser(description='文档生成工具')
    parser.add_argument('--analysis-file', required=True, help='分析结果文件')
    parser.add_argument('--output-dir', required=True, help='文档输出目录')
    parser.add_argument('--config-dir', help='配置文件目录')
    parser.add_argument('--template', help='文档模板文件')

    args = parser.parse_args()

    generator = DocGenerator(
        args.analysis_file,
        args.output_dir,
        args.config_dir,
        args.template
    )
    generator.generate()


if __name__ == '__main__':
    main()