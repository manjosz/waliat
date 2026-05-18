# -*- coding: utf-8 -*-
"""
检查 Git 仓库状态
包括当前分支、未提交的更改、子模块状态等
"""

import sys
import subprocess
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


def check_current_branch():
    """检查当前分支"""
    print("=" * 60)
    print("当前分支")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['branch', '--show-current'])
    if code == 0:
        print(f"分支: {stdout.strip()}")
        return stdout.strip()
    else:
        print(f"错误: {stderr}")
        return None


def check_uncommitted_changes():
    """检查未提交的更改"""
    print("\n" + "=" * 60)
    print("未提交的更改")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['status', '--short'])
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有未提交的更改")
    else:
        print(f"错误: {stderr}")


def check_submodules():
    """检查子模块状态"""
    print("\n" + "=" * 60)
    print("子模块状态")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['submodule', 'status'])
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有子模块")
    else:
        print(f"错误: {stderr}")


def check_git_log():
    """检查最近的提交"""
    print("\n" + "=" * 60)
    print("最近 5 次提交")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['log', '--oneline', '-5'])
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有提交记录")
    else:
        print(f"错误: {stderr}")


def main():
    print("\n")
    print("╔" + "=" * 58 + "╗")
    print("║" + " " * 15 + "Git 仓库状态检查" + " " * 27 + "║")
    print("╚" + "=" * 58 + "╝")
    print()
    
    check_current_branch()
    check_uncommitted_changes()
    check_submodules()
    check_git_log()
    
    print("\n" + "=" * 60)
    print("检查完成！")
    print("=" * 60)
    
    return 0


if __name__ == '__main__':
    sys.exit(main())

