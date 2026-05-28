# -*- coding: utf-8 -*-
"""
检查 Git 仓库状态
包括当前分支、未提交的更改、子模块状态等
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


def check_current_branch(cwd=None):
    """检查当前分支"""
    print("=" * 60)
    print("当前分支")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['branch', '--show-current'], cwd=cwd)
    if code == 0:
        print(f"分支: {stdout.strip()}")
        return stdout.strip()
    else:
        print(f"错误: {stderr}")
        return None


def check_uncommitted_changes(cwd=None):
    """检查未提交的更改"""
    print("\n" + "=" * 60)
    print("未提交的更改")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['status', '--short'], cwd=cwd)
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有未提交的更改")
    else:
        print(f"错误: {stderr}")


def check_submodules(cwd=None):
    """检查子模块状态"""
    print("\n" + "=" * 60)
    print("子模块状态")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['submodule', 'status'], cwd=cwd)
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有子模块")
    else:
        print(f"错误: {stderr}")


def check_git_log(cwd=None):
    """检查最近的提交"""
    print("\n" + "=" * 60)
    print("最近 5 次提交")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['log', '--oneline', '-5'], cwd=cwd)
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有提交记录")
    else:
        print(f"错误: {stderr}")


def main():
    parser = argparse.ArgumentParser(description='检查 Git 仓库状态（包括分支、未提交变更、子模块、最近提交）')
    parser.add_argument('--path', type=str, default=None, help='目标仓库路径（可选，默认为当前目录）')
    args = parser.parse_args()
    
    cwd = Path(args.path).resolve() if args.path else None
    
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "Git 仓库状态检查" + " " * 27 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    check_current_branch(cwd)
    check_uncommitted_changes(cwd)
    check_submodules(cwd)
    check_git_log(cwd)
    
    print("\n" + "=" * 60)
    print("检查完成！")
    print("=" * 60)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

