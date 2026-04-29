#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""自动化记忆管理工具 - 自动清理、优化、备份和监控记忆系统

跨平台支持: Windows、Linux、macOS
"""

import argparse
import os
import sys
import shutil
import platform
from datetime import datetime, timedelta
from pathlib import Path
import json

# 平台检测
PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"
IS_LINUX = PLATFORM == "Linux"
IS_MACOS = PLATFORM == "Darwin"

# 设置控制台编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

class MemoryAutoManager:
    """自动化记忆管理器"""
    
    def __init__(self, memory_path="memory"):
        self.memory_path = Path(memory_path)
        self.config = self.load_config()
    
    def load_config(self):
        """加载配置文件"""
        config_path = self.memory_path / "config.json"
        default_config = {
            "short_term_retention_days": 7,
            "context_retention_days": 30,
            "auto_clean_enabled": True,
            "auto_backup_enabled": True,
            "backup_interval_days": 7,
            "health_check_enabled": True
        }
        
        if config_path.exists():
            try:
                config = json.loads(config_path.read_text(encoding='utf-8'))
                # 合并配置，确保所有默认键都存在
                return {**default_config, **config}
            except:
                return default_config
        return default_config
    
    def get_file_age_days(self, file_path):
        """获取文件年龄（天数）"""
        mtime = file_path.stat().st_mtime
        file_date = datetime.fromtimestamp(mtime)
        return (datetime.now() - file_date).days
    
    def clean_expired_memory(self):
        """清理过期记忆"""
        cleaned_count = 0
        
        # 清理短期记忆（默认7天）
        short_term_path = self.memory_path / "short-term"
        if short_term_path.exists():
            for item in short_term_path.rglob("*"):
                if item.is_file() and self.get_file_age_days(item) > self.config["short_term_retention_days"]:
                    item.unlink()
                    cleaned_count += 1
        
        # 清理上下文记忆（默认30天）
        context_path = self.memory_path / "context"
        if context_path.exists():
            for item in context_path.rglob("*"):
                if item.is_file() and self.get_file_age_days(item) > self.config["context_retention_days"]:
                    item.unlink()
                    cleaned_count += 1
        
        return cleaned_count
    
    def optimize_memory(self):
        """优化记忆存储"""
        optimizations = []
        
        # 压缩空目录
        for dirpath, dirnames, filenames in os.walk(self.memory_path, topdown=False):
            if not dirnames and not filenames:
                os.rmdir(dirpath)
                optimizations.append(f"删除空目录: {dirpath}")
        
        # 合并重复文件（基于内容哈希）
        file_hashes = {}
        for filepath in self.memory_path.rglob("*.md"):
            try:
                content = filepath.read_bytes()
                file_hash = hash(content)
                if file_hash in file_hashes:
                    filepath.unlink()
                    optimizations.append(f"删除重复文件: {filepath}")
                else:
                    file_hashes[file_hash] = filepath
            except:
                pass
        
        return optimizations
    
    def backup_memory(self):
        """备份记忆系统"""
        backup_dir = self.memory_path / "backups"
        backup_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = backup_dir / f"backup_{timestamp}"
        backup_path.mkdir(exist_ok=True)
        
        # 复制记忆目录（只复制存在的目录）
        if (self.memory_path / "long-term").exists():
            shutil.copytree(self.memory_path / "long-term", backup_path / "long-term")
        if (self.memory_path / "context").exists():
            shutil.copytree(self.memory_path / "context", backup_path / "context")
        if (self.memory_path / "short-term").exists():
            shutil.copytree(self.memory_path / "short-term", backup_path / "short-term")
        
        # 创建备份元数据
        metadata = {
            "timestamp": datetime.now().isoformat(),
            "version": "1.0",
            "description": "Auto backup by MemoryAutoManager"
        }
        (backup_path / "metadata.json").write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
        
        return str(backup_path)
    
    def check_health(self):
        """检查记忆系统健康状态"""
        issues = []
        
        # 检查目录结构完整性
        required_dirs = ["long-term", "context", "short-term"]
        for dir_name in required_dirs:
            if not (self.memory_path / dir_name).exists():
                issues.append(f"缺失目录: {dir_name}")
        
        # 检查文件编码
        for md_file in self.memory_path.rglob("*.md"):
            try:
                md_file.read_text(encoding='utf-8')
            except UnicodeDecodeError:
                issues.append(f"编码错误: {md_file}")
        
        # 检查文件数量（预警阈值）
        total_files = len(list(self.memory_path.rglob("*.md")))
        if total_files > 1000:
            issues.append(f"文件数量过多: {total_files} 个（建议优化）")
        
        return issues
    
    def run_all(self):
        """运行所有自动化任务"""
        results = {
            "cleaned_count": 0,
            "optimizations": [],
            "backup_path": None,
            "health_issues": []
        }
        
        if self.config["auto_clean_enabled"]:
            results["cleaned_count"] = self.clean_expired_memory()
        
        results["optimizations"] = self.optimize_memory()
        
        if self.config["auto_backup_enabled"]:
            results["backup_path"] = self.backup_memory()
        
        if self.config["health_check_enabled"]:
            results["health_issues"] = self.check_health()
        
        return results

def main():
    parser = argparse.ArgumentParser(description='自动化记忆管理工具')
    subparsers = parser.add_subparsers(dest='command', help='命令')
    
    # 运行所有任务
    subparsers.add_parser('run', help='运行所有自动化任务')
    
    # 单独清理
    clean_parser = subparsers.add_parser('clean', help='清理过期记忆')
    
    # 单独优化
    optimize_parser = subparsers.add_parser('optimize', help='优化记忆存储')
    
    # 单独备份
    backup_parser = subparsers.add_parser('backup', help='备份记忆系统')
    
    # 健康检查
    health_parser = subparsers.add_parser('health', help='检查记忆系统健康状态')
    
    # 设置配置
    config_parser = subparsers.add_parser('config', help='查看/修改配置')
    config_parser.add_argument('--short-term-retention', type=int, help='短期记忆保留天数')
    config_parser.add_argument('--context-retention', type=int, help='上下文记忆保留天数')
    
    args = parser.parse_args()
    
    manager = MemoryAutoManager()
    
    if args.command == 'run':
        results = manager.run_all()
        print("[OK] 自动化记忆管理完成")
        print(f"   清理过期文件: {results['cleaned_count']} 个")
        print(f"   优化操作: {len(results['optimizations'])} 项")
        print(f"   备份: {'已创建' if results['backup_path'] else '跳过'}")
        if results['health_issues']:
            print("   [WARN] 健康问题:")
            for issue in results['health_issues']:
                print(f"     - {issue}")
    
    elif args.command == 'clean':
        count = manager.clean_expired_memory()
        print(f"[OK] 清理完成，共删除 {count} 个过期文件")
    
    elif args.command == 'optimize':
        optimizations = manager.optimize_memory()
        print(f"[OK] 优化完成，共执行 {len(optimizations)} 项优化")
        for opt in optimizations:
            print(f"   - {opt}")
    
    elif args.command == 'backup':
        path = manager.backup_memory()
        print(f"[OK] 备份完成: {path}")
    
    elif args.command == 'health':
        issues = manager.check_health()
        if issues:
            print("[WARN] 发现健康问题:")
            for issue in issues:
                print(f"   - {issue}")
        else:
            print("[OK] 记忆系统健康检查通过")
    
    elif args.command == 'config':
        config = manager.config
        if args.short_term_retention:
            config["short_term_retention_days"] = args.short_term_retention
        if args.context_retention:
            config["context_retention_days"] = args.context_retention
        
        config_path = manager.memory_path / "config.json"
        config_path.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
        print("[OK] 配置已更新")
        print(json.dumps(config, ensure_ascii=False, indent=2))
    
    else:
        parser.print_help()
        return 1
    
    return 0

if __name__ == '__main__':
    sys.exit(main())