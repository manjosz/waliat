# -*- coding: utf-8 -*-
"""
Git 通用操作工具
支持多种 Git 操作：状态检查、提交、推送、拉取、分支管理等
"""

import sys
import subprocess
import argparse
from pathlib import Path

# 设置输出编码为 UTF-8
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')


def run_git_command(args, cwd=None):
    """
    运行 Git 命令
    :param args: Git 命令参数列表
    :param cwd: 工作目录
    :return: (返回码, 输出, 错误)
    """
    try:
        result = subprocess.run(
            ['git'] + args,
            capture_output=True,
            text=True,
            encoding='utf-8',
            cwd=cwd
        )
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, '', str(e)


def check_git_status():
    """检查 Git 状态"""
    print("=" * 60)
    print("检查 Git 状态...")
    print("=" * 60)
    
    code, stdout, stderr = run_git_command(['status'])
    if code == 0:
        print(stdout)
    else:
        print(f"错误: {stderr}")
        return False
    return True


def git_commit(message):
    """提交更改"""
    print("=" * 60)
    print(f"提交更改: {message}")
    print("=" * 60)
    
    # 先添加所有更改
    code, _, stderr = run_git_command(['add', '.'])
    if code != 0:
        print(f"添加文件错误: {stderr}")
        return False
    
    # 提交
    code, stdout, stderr = run_git_command(['commit', '-m', message])
    if code == 0:
        print(stdout)
        print("提交成功！")
        return True
    else:
        print(f"提交错误: {stderr}")
        return False


def git_push():
    """推送到远程"""
    print("=" * 60)
    print("推送到远程仓库...")
    print("=" * 60)
    
    code, stdout, stderr = run_git_command(['push'])
    if code == 0:
        print(stdout)
        print("推送成功！")
        return True
    else:
        print(f"推送错误: {stderr}")
        return False


def git_pull():
    """拉取最新变更"""
    print("=" * 60)
    print("拉取最新变更...")
    print("=" * 60)
    
    code, stdout, stderr = run_git_command(['pull'])
    if code == 0:
        print(stdout)
        print("拉取成功！")
        return True
    else:
        print(f"拉取错误: {stderr}")
        return False


def git_create_branch(branch_name):
    """创建新分支"""
    print("=" * 60)
    print(f"创建分支: {branch_name}")
    print("=" * 60)
    
    code, stdout, stderr = run_git_command(['checkout', '-b', branch_name])
    if code == 0:
        print(stdout)
        print(f"分支 {branch_name} 创建成功！")
        return True
    else:
        print(f"创建分支错误: {stderr}")
        return False


def main():
    parser = argparse.ArgumentParser(description='Git 通用操作工具')
    parser.add_argument('--status', action='store_true', help='检查 Git 状态')
    parser.add_argument('--commit', type=str, help='提交更改（需提供提交信息）')
    parser.add_argument('--push', action='store_true', help='推送到远程')
    parser.add_argument('--pull', action='store_true', help='拉取最新变更')
    parser.add_argument('--branch', type=str, help='创建新分支（需提供分支名）')
    
    args = parser.parse_args()
    
    # 如果没有指定参数，显示帮助
    if not (args.status or args.commit or args.push or args.pull or args.branch):
        parser.print_help()
        return 0
    
    success = True
    
    if args.status:
        success = success and check_git_status()
    
    if args.commit:
        success = success and git_commit(args.commit)
    
    if args.push:
        success = success and git_push()
    
    if args.pull:
        success = success and git_pull()
    
    if args.branch:
        success = success and git_create_branch(args.branch)
    
    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())

