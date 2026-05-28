# -*- coding: utf-8 -*-
"""
Git 通用操作工具（跨平台）
支持完整的 Git 工作流：状态检查、暂存、敏感信息扫描、提交、推送、日志等。
仅依赖 Python 标准库，可在 Windows/Linux/macOS 上运行。
"""

import sys
import subprocess
import argparse
import re
from pathlib import Path

# 设置输出编码为 UTF-8（跨平台）
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')


def run_git_command(args, cwd=None):
    """运行 Git 命令，跨平台封装"""
    try:
        result = subprocess.run(
            ['git'] + args,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='replace',
            cwd=cwd
        )
        return result.returncode, result.stdout, result.stderr
    except FileNotFoundError:
        print("错误: 未找到 git 命令。请确保 Git 已安装并加入 PATH。")
        return -1, '', 'git not found'
    except Exception as e:
        return -1, '', str(e)


# ── 敏感信息检测模式（跨平台正则匹配）──
SENSITIVE_PATTERNS = [
    (r'-----BEGIN\s+(RSA\s+)?PRIVATE\s+KEY-----', '私钥（Private Key）'),
    (r'(?i)(api[_-]?key|apikey)\s*[:=]\s*["\']?.+', 'API Key'),
    (r'(?i)(password|passwd|pwd)\s*[:=]\s*["\']?.+', '密码'),
    (r'(?i)(secret|token)\s*[:=]\s*["\']?.+', '密钥/Token'),
    (r'(?i)sk-[a-zA-Z0-9]{20,}', 'Stripe Secret Key'),
    (r'(?i)ghp_[a-zA-Z0-9]{36,}', 'GitHub Personal Token'),
    (r'(?i)gho_[a-zA-Z0-9]{36,}', 'GitHub OAuth Token'),
    (r'(?i)AKIA[0-9A-Z]{16}', 'AWS Access Key'),
    (r'(?i)(?:-----BEGIN\s+CERTIFICATE-----)', '证书文件'),
    (r'(?i)(?:jwt|bearer)\s+[a-zA-Z0-9_\-]+\.[a-zA-Z0-9_\-]+\.[a-zA-Z0-9_\-]+', 'JWT Token'),
    (r'(?i)(?:slack|discord|teams)\.(?:com|app)\/.*token', '聊天工具 Token'),
]


def check_sensitive_in_diff(diff_text):
    """扫描 diff 内容中的敏感信息模式"""
    findings = []
    for i, line in enumerate(diff_text.split('\n'), 1):
        # 只检查新增行（以 + 开头，排除 +++）
        if not line.startswith('+') or line.startswith('+++'):
            continue
        for pattern, label in SENSITIVE_PATTERNS:
            if re.search(pattern, line):
                findings.append((i, label, line.strip()[:120]))
                break
    return findings


def cmd_status():
    """检查 Git 状态"""
    code, stdout, stderr = run_git_command(['status'])
    if code == 0:
        print(stdout)
        return True
    else:
        print(f"错误: {stderr}")
        return False


def cmd_suggest():
    """建议可暂存的文件列表"""
    print("=" * 60)
    print("可提交的文件")
    print("=" * 60)

    code, stdout, stderr = run_git_command(['status', '--short'])
    if code != 0:
        print(f"错误: {stderr}")
        return False

    if not stdout.strip():
        print("没有未跟踪或已修改的文件。工作区干净。")
        return True

    modified = []
    untracked = []
    staged = []

    for line in stdout.split('\n'):
        line = line.strip()
        if not line:
            continue
        status = line[:2]
        path = line[3:]
        if status == '??':
            untracked.append(path)
        elif status[0] != ' ':
            staged.append(path)
        else:
            modified.append(path)

    if staged:
        print(f"\n📦 已暂存（{len(staged)} 个文件）:")
        for f in staged:
            print(f"   {f}")
    if modified:
        print(f"\n📝 已修改（{len(modified)} 个文件）:")
        for f in modified:
            print(f"   git add {f}")
    if untracked:
        print(f"\n🆕 未跟踪（{len(untracked)} 个文件）:")
        for f in untracked:
            print(f"   git add {f}")

    print(f"\n共 {len(staged)} 个已暂存 + {len(modified)} 个已修改 + {len(untracked)} 个未跟踪")
    return True


def cmd_stage(files):
    """暂存指定文件，并自动扫描敏感信息"""
    if not files:
        print("错误: --stage 需要指定文件路径")
        return False

    print("=" * 60)
    print("暂存文件...")
    print("=" * 60)

    for f in files:
        code, _, stderr = run_git_command(['add', f])
        if code == 0:
            print(f"  ✅ 已暂存: {f}")
        else:
            print(f"  ❌ 暂存失败: {f} — {stderr.strip()}")
            return False

    # 自动扫描敏感信息
    print("\n--- 扫描暂存区敏感信息 ---")
    code, diff_out, _ = run_git_command(['diff', '--cached'])
    if code == 0 and diff_out:
        findings = check_sensitive_in_diff(diff_out)
        if findings:
            print("\n⚠️  检测到可能的敏感信息:")
            for lineno, label, content in findings:
                print(f"  行 {lineno} [{label}]: {content}")
            print("\n建议: 移除敏感信息后再提交。使用 `git reset HEAD <file>` 取消暂存。")
            return False
        else:
            print("  未检测到敏感信息 ✅")
    else:
        print("  (无暂存内容可扫描)")

    return True


def cmd_commit(message):
    """提交已暂存的变更"""
    print("=" * 60)
    print(f"提交变更: {message}")
    print("=" * 60)

    # 先检查是否有暂存内容
    code, diff_out, _ = run_git_command(['diff', '--cached', '--stat'])
    if code != 0 or not diff_out.strip():
        print("错误: 没有已暂存的变更。请先使用 --stage 或 git add 暂存文件。")
        return False

    code, stdout, stderr = run_git_command(['commit', '-m', message])
    if code == 0:
        print(stdout)
        print("提交成功！")
        return True
    else:
        error_msg = stderr.strip()
        print(f"提交错误: {error_msg}")

        # 智能提示常见错误
        if "not a git repository" in error_msg.lower():
            print("提示: 当前目录不是 Git 仓库。请确认工作目录正确。")
        elif "nothing to commit" in error_msg.lower():
            print("提示: 没有待提交的变更。请先暂存文件（--stage 或 git add）。")
        elif "please tell me who you are" in error_msg.lower():
            print("提示: Git 用户信息未配置。执行:")
            print('  git config --global user.name "Your Name"')
            print('  git config --global user.email "your@email.com"')

        return False


def cmd_push():
    """推送到远程"""
    print("=" * 60)
    print("推送到远程仓库...")
    print("=" * 60)

    # 先检查是否有远程仓库
    code, remote_out, _ = run_git_command(['remote'])
    if code != 0 or not remote_out.strip():
        print("错误: 没有配置远程仓库。请先添加远程: git remote add origin <url>")
        return False

    code, stdout, stderr = run_git_command(['push'])
    if code == 0:
        print(stdout)
        print("推送成功！")
        return True
    else:
        error_msg = stderr.strip()
        print(f"推送错误: {error_msg}")

        # 智能提示常见错误
        if "non-fast-forward" in error_msg:
            print("\n⚠️  推送被拒绝（非快进更新）。")
            print("建议: 运行 --push-safe 自动执行 pull --rebase 后重试。")
        elif "failed to push some refs" in error_msg:
            print("\n提示: 远程有本地没有的提交。请先拉取最新变更。")
        elif "could not read Username" in error_msg or "Authentication failed" in error_msg:
            print("\n提示: 认证失败。请检查 Git 凭据配置。")

        return False


def cmd_push_safe():
    """安全推送：自动处理 non-fast-forward 拒绝"""
    print("=" * 60)
    print("安全推送（自动处理冲突）...")
    print("=" * 60)

    # 第一步：尝试直接推送
    code, _, stderr = run_git_command(['push'])
    if code == 0:
        print("推送成功！")
        return True

    # 第二步：如果被拒绝，尝试 rebase 后重试
    if "non-fast-forward" in stderr:
        print("检测到非快进拒绝，尝试 git pull --rebase...")
        code2, out2, err2 = run_git_command(['pull', '--rebase'])
        if code2 != 0:
            print(f"pull --rebase 失败: {err2}")
            print("提示: 存在合并冲突，请手动解决后重试。")
            return False
        print(out2)

        # 第三步：重试推送
        print("重新推送...")
        code3, out3, err3 = run_git_command(['push'])
        if code3 == 0:
            print("推送成功！（已自动处理非快进拒绝）")
            return True
        else:
            print(f"重试推送仍失败: {err3}")
            return False

    print(f"推送失败（非 non-fast-forward 错误）: {stderr}")
    return False


def cmd_pull():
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
        error_msg = stderr.strip()
        print(f"拉取错误: {error_msg}")
        if "conflict" in error_msg.lower():
            print("提示: 存在合并冲突。请手动解决冲突后执行 git add 和 git commit。")
        return False


def cmd_branch(branch_name):
    """创建并切换到新分支"""
    print("=" * 60)
    print(f"创建分支: {branch_name}")
    print("=" * 60)

    code, stdout, stderr = run_git_command(['checkout', '-b', branch_name])
    if code == 0:
        print(stdout)
        print(f"分支 {branch_name} 创建并切换成功！")
        return True
    else:
        error_msg = stderr.strip()
        print(f"创建分支错误: {error_msg}")
        if "already exists" in error_msg:
            # 分支已存在，尝试切换
            code2, _, _ = run_git_command(['checkout', branch_name])
            if code2 == 0:
                print(f"分支 {branch_name} 已存在，已切换到该分支。")
                return True
        return False


def cmd_log(count=3):
    """查看最近提交记录"""
    print("=" * 60)
    print(f"最近 {count} 次提交")
    print("=" * 60)

    code, stdout, stderr = run_git_command(['log', '--oneline', f'-{count}'])
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("（没有提交记录）")
        return True
    else:
        print(f"错误: {stderr}")
        return False


def cmd_amend(message):
    """修改最后一次提交信息"""
    print("=" * 60)
    print("修改最后一次提交...")
    print("=" * 60)

    code, _, stderr = run_git_command(['commit', '--amend', '-m', message])
    if code == 0:
        print(f"已修改为: {message}")
        return True
    else:
        error_msg = stderr.strip()
        print(f"修改失败: {error_msg}")
        if "no changes" in error_msg.lower():
            print("提示: 提交信息已是最新，无变更。")
        return False


def cmd_check_staged_sensitive():
    """扫描已暂存文件的敏感信息"""
    print("=" * 60)
    print("扫描暂存区敏感信息...")
    print("=" * 60)

    code, diff_out, _ = run_git_command(['diff', '--cached'])
    if code != 0:
        print("错误: 无法获取暂存区内容。")
        return False

    if not diff_out.strip():
        print("暂存区为空，无需扫描。")
        return True

    findings = check_sensitive_in_diff(diff_out)
    if findings:
        print(f"\n⚠️  发现 {len(findings)} 处可能的敏感信息:\n")
        for lineno, label, content in findings:
            print(f"  [{label}] 行 {lineno}: {content}")
        print("\n建议: 移除敏感信息后再提交。使用 `git reset HEAD <file>` 取消暂存。")
        return False
    else:
        print("  未检测到敏感信息 ✅")
        return True


def main():
    parser = argparse.ArgumentParser(
        description='Git 通用操作工具（跨平台）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
完整工作流示例:
  python scripts/git_operations.py --suggest
  python scripts/git_operations.py --stage file1.py file2.py
  python scripts/git_operations.py --commit "feat: 添加功能"
  python scripts/git_operations.py --push-safe
  python scripts/git_operations.py --log
        """)
    parser.add_argument('--status', action='store_true', help='检查 Git 状态')
    parser.add_argument('--suggest', action='store_true', help='列出可暂存/提交的文件')
    parser.add_argument('--stage', type=str, nargs='+', metavar='FILE', help='暂存指定文件 + 自动敏感信息扫描')
    parser.add_argument('--commit', type=str, metavar='MSG', help='提交已暂存的变更（需提供提交信息）')
    parser.add_argument('--push', action='store_true', help='推送到远程')
    parser.add_argument('--push-safe', action='store_true', help='安全推送（自动 pull --rebase 处理非快进拒绝）')
    parser.add_argument('--pull', action='store_true', help='拉取最新变更')
    parser.add_argument('--branch', type=str, metavar='NAME', help='创建并切换到新分支')
    parser.add_argument('--log', type=int, nargs='?', const=3, metavar='N', help='查看最近 N 次提交（默认 3）')
    parser.add_argument('--amend', type=str, metavar='MSG', help='修改最后一次提交信息')
    parser.add_argument('--check-sensitive', action='store_true', help='扫描已暂存文件中的敏感信息')

    args = parser.parse_args()

    # 无参数 → 显示帮助
    has_action = any([
        args.status, args.suggest, args.stage, args.commit,
        args.push, args.push_safe, args.pull, args.branch,
        args.log is not None, args.amend, args.check_sensitive
    ])
    if not has_action:
        parser.print_help()
        return 0

    success = True

    if args.status:
        success = success and cmd_status()
    if args.suggest:
        success = success and cmd_suggest()
    if args.stage:
        success = success and cmd_stage(args.stage)
    if args.check_sensitive:
        success = success and cmd_check_staged_sensitive()
    if args.commit:
        success = success and cmd_commit(args.commit)
    if args.push:
        success = success and cmd_push()
    if args.push_safe:
        success = success and cmd_push_safe()
    if args.pull:
        success = success and cmd_pull()
    if args.branch:
        success = success and cmd_branch(args.branch)
    if args.log is not None:
        success = success and cmd_log(args.log)
    if args.amend:
        success = success and cmd_amend(args.amend)

    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
