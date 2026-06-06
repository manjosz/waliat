# -*- coding: utf-8 -*-
"""
Git 通用操作工具（跨平台）
支持完整的 Git 工作流：状态检查、暂存、敏感信息扫描、提交、推送、日志等。
仅依赖 Python 标准库，可在 Windows/Linux/macOS 上运行。

跨平台特性：
- 使用 Python subprocess 封装所有 Git 操作，避免 shell 语法差异
- 自动检测操作系统并适配路径分隔符
- 统一的 UTF-8 编码处理
- 无硬编码的平台特定命令
"""

import sys
import subprocess
import argparse
import re
import os
from pathlib import Path

# 设置输出编码为 UTF-8（跨平台）
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')


# ── 参数验证函数 ──
def validate_branch_name(name):
    """验证分支名称是否合法"""
    if not name or not name.strip():
        return False, "分支名称不能为空"
    if '/' in name:
        return False, "分支名称不能包含斜杠"
    if len(name) > 255:
        return False, "分支名称过长（最大255字符）"
    return True, ""


def validate_tag_name(name):
    """验证标签名称是否合法"""
    if not name or not name.strip():
        return False, "标签名称不能为空"
    if len(name) > 255:
        return False, "标签名称过长（最大255字符）"
    return True, ""


def validate_file_path(path_str, base_dir=None):
    """验证文件路径是否安全（使用 abspath 解析，防止路径遍历）
    
    使用 os.path.abspath/os.path.realpath 解析后的路径必须在基准目录内。
    相比黑名单（禁止 `..`），此方法允许合法的 `..` 路径（如子模块 `../sub`），
    同时阻止 `../../../etc/passwd` 类的恶意路径遍历。
    """
    if not path_str or not path_str.strip():
        return False, "路径不能为空"
    
    try:
        # 解析绝对路径
        if base_dir:
            resolved = os.path.realpath(os.path.join(os.path.realpath(base_dir), path_str))
            base = os.path.realpath(base_dir)
        else:
            resolved = os.path.realpath(path_str)
            base = os.path.realpath(os.getcwd())
        
        # 检查解析后的路径是否在基准目录内（防止路径遍历攻击）
        # 如果路径以基准目录开头，则为安全路径
        if not resolved.startswith(base + os.sep) and resolved != base:
            return False, f"路径 '{path_str}' 解析后 '{resolved}' 超出基准目录 '{base}'"
    except (ValueError, OSError) as e:
        return False, f"路径解析失败: {e}"
    
    return True, ""


# 平台检测
PLATFORM_WINDOWS = sys.platform.startswith('win')
PLATFORM_LINUX = sys.platform.startswith('linux')
PLATFORM_MAC = sys.platform.startswith('darwin')

# 默认工作目录（可通过 --cwd 设置，用于子模块等非当前目录操作）
_DEFAULT_CWD = None

def get_platform_name():
    """获取平台名称（用于日志和错误信息）"""
    if PLATFORM_WINDOWS:
        return "Windows"
    elif PLATFORM_LINUX:
        return "Linux"
    elif PLATFORM_MAC:
        return "macOS"
    else:
        return "Unknown"


def run_git_command(args, cwd=None):
    """运行 Git 命令，跨平台封装"""
    if cwd is None:
        cwd = _DEFAULT_CWD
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
        line = line.rstrip('\n')
        if not line:
            continue
        stripped = line.lstrip()
        indent_len = len(line) - len(stripped)
        # 状态码后跟空格，然后是路径
        # 如 " M file" 或 "M  file" 或 "?? file"
        remaining = stripped
        # 提取状态码（1-2个字符）
        status_code = ''
        for i, c in enumerate(remaining):
            if c == ' ':
                break
            status_code += c
        # 路径从状态码后的第一个空格开始
        path_start = len(status_code)
        while path_start < len(remaining) and remaining[path_start] == ' ':
            path_start += 1
        path = remaining[path_start:] if path_start < len(remaining) else ''
        
        if status_code == '??':
            untracked.append(path)
        elif len(status_code) == 1 and status_code[0] != ' ':
            staged.append(path)
        elif len(status_code) == 2:
            if status_code[0] != ' ':
                staged.append(path)
            if status_code[1] != ' ' and path not in staged:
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

    # 路径安全验证（基于当前工作目录）
    base = _DEFAULT_CWD
    for f in files:
        valid, msg = validate_file_path(f, base_dir=base)
        if not valid:
            print(f"❌ 文件路径不安全: {f} - {msg}")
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


def cmd_checkout(branch_name):
    """切换到指定分支"""
    print("=" * 60)
    print(f"切换到分支: {branch_name}")
    print("=" * 60)

    code, stdout, stderr = run_git_command(['checkout', branch_name])
    if code == 0:
        print(f"✅ 已切换到分支 '{branch_name}'")
        print(stdout)
        return True
    else:
        print(f"❌ 切换失败: {stderr}")
        return False


def cmd_branch(branch_name):
    """创建并切换到新分支"""
    # 参数验证
    valid, msg = validate_branch_name(branch_name)
    if not valid:
        print(f"❌ {msg}")
        return False
    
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


# ── 组合操作（跨平台安全）──
def cmd_commit_all(message):
    """自动暂存所有修改并提交（组合操作，跨平台安全）"""
    print("=" * 60)
    print(f"[组合操作] 自动暂存并提交: {message}")
    print(f"运行平台: {get_platform_name()}")
    print("=" * 60)

    # 第一步：暂存所有修改
    print("\n--- 步骤1: 暂存所有修改 ---")
    code, _, stderr = run_git_command(['add', '.'])
    if code != 0:
        print(f"❌ 暂存失败: {stderr}")
        return False
    
    # 检查是否有暂存内容
    code_check, diff_out, _ = run_git_command(['diff', '--cached', '--name-only'])
    
    # 如果没有暂存内容，尝试强制添加（处理子模块更新等场景）
    if not diff_out.strip():
        print("(无暂存内容，尝试强制添加子模块变更...)")
        code_force, _, stderr_force = run_git_command(['add', '-f', '.'])
        if code_force != 0:
            print(f"❌ 强制暂存失败: {stderr_force}")
            return False
        code_check, diff_out, _ = run_git_command(['diff', '--cached', '--name-only'])
    
    print("✅ 已暂存所有修改")

    # 第二步：扫描敏感信息
    print("\n--- 步骤2: 扫描敏感信息 ---")
    code, diff_out, _ = run_git_command(['diff', '--cached'])
    if code == 0 and diff_out:
        findings = check_sensitive_in_diff(diff_out)
        if findings:
            print("\n❌ 检测到可能的敏感信息:")
            for lineno, label, content in findings:
                print(f"  行 {lineno} [{label}]: {content}")
            print("\n建议: 移除敏感信息后再提交。已自动取消暂存。")
            run_git_command(['reset'])
            return False
        else:
            print("✅ 未检测到敏感信息")
    else:
        print("(无暂存内容可扫描)")

    # 第三步：提交
    print("\n--- 步骤3: 提交变更 ---")
    return cmd_commit(message)


def cmd_push_all(message):
    """自动暂存 + 提交 + 安全推送（完整工作流，跨平台安全）"""
    print("=" * 60)
    print(f"[组合操作] 完整推送流程: {message}")
    print(f"运行平台: {get_platform_name()}")
    print("=" * 60)

    # 步骤1：暂存并提交
    if not cmd_commit_all(message):
        print("\n❌ 提交阶段失败，终止推送流程")
        return False

    # 步骤2：安全推送
    print("\n--- 步骤4: 安全推送 ---")
    return cmd_push_safe()


def cmd_init():
    """初始化 Git 仓库（跨平台）"""
    print("=" * 60)
    print(f"初始化 Git 仓库")
    print(f"运行平台: {get_platform_name()}")
    print("=" * 60)

    git_dir = Path('.') / '.git'
    if git_dir.exists():
        print(f"❌ 当前目录已是 Git 仓库")
        return False

    code, stdout, stderr = run_git_command(['init'])
    if code == 0:
        print("✅ Git 仓库初始化成功")
        print(stdout)
        code2, _, _ = run_git_command(['branch', '-m', 'main'])
        if code2 == 0:
            print("✅ 默认分支已设置为 'main'")
        return True
    else:
        print(f"❌ 初始化失败: {stderr}")
        return False


# ── 差异查看 ──
def cmd_diff():
    """查看工作区差异"""
    print("=" * 60)
    print("工作区差异（未暂存的变更）")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['diff'])
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有未暂存的变更")
        return True
    else:
        print(f"错误: {stderr}")
        return False


def cmd_diff_staged():
    """查看已暂存的差异"""
    print("=" * 60)
    print("暂存区差异（已暂存待提交的变更）")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['diff', '--cached'])
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有已暂存的变更")
        return True
    else:
        print(f"错误: {stderr}")
        return False


# ── 重置操作 ──
def cmd_reset(files=None):
    """取消暂存指定文件"""
    print("=" * 60)
    print("取消暂存")
    print("=" * 60)
    
    if files:
        for f in files:
            code, _, stderr = run_git_command(['reset', 'HEAD', '--', f])
            if code == 0:
                print(f"✅ 已取消暂存: {f}")
            else:
                print(f"❌ 取消失败: {f} - {stderr.strip()}")
    else:
        code, _, stderr = run_git_command(['reset'])
        if code == 0:
            print("✅ 已取消所有暂存")
        else:
            print(f"❌ 取消失败: {stderr}")
            return False
    return True


def cmd_reset_hard():
    """丢弃所有未提交变更（危险操作）"""
    print("=" * 60)
    print("⚠️  ⚠️  ⚠️  危险操作警告")
    print("=" * 60)
    print("此操作将丢弃所有未提交的本地变更！")
    print("已暂存和未暂存的修改都将被永久删除！")
    print("=" * 60)
    
    # 添加确认机制
    try:
        confirm = input("确认要继续吗？输入 'YES' 确认: ")
    except EOFError:
        print("\n操作已取消")
        return False
    
    if confirm.strip() != 'YES':
        print("操作已取消")
        return False
    
    print("\n正在执行重置...")
    code, stdout, stderr = run_git_command(['reset', '--hard'])
    if code == 0:
        print("✅ 已重置到最新提交状态")
        return True
    else:
        print(f"❌ 重置失败: {stderr}")
        return False


# ── 远程操作 ──
def cmd_fetch():
    """获取远程更新（不合并）"""
    print("=" * 60)
    print("获取远程更新...")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['fetch'])
    if code == 0:
        print(stdout if stdout.strip() else "✅ 已获取远程更新")
        return True
    else:
        print(f"错误: {stderr}")
        return False


def cmd_remote_add(name, url):
    """添加远程仓库"""
    print("=" * 60)
    print(f"添加远程仓库: {name} -> {url}")
    print("=" * 60)
    code, _, stderr = run_git_command(['remote', 'add', name, url])
    if code == 0:
        print(f"✅ 已添加远程仓库")
        return True
    else:
        print(f"❌ 添加失败: {stderr}")
        return False


def cmd_remote_list():
    """列出远程仓库"""
    print("=" * 60)
    print("远程仓库列表")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['remote', '-v'])
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有配置远程仓库")
        return True
    else:
        print(f"错误: {stderr}")
        return False


# ── 标签管理 ──
def cmd_tag(tag_name=None, message=None):
    """创建标签"""
    # 参数验证
    if tag_name:
        valid, msg = validate_tag_name(tag_name)
        if not valid:
            print(f"❌ {msg}")
            return False
    
    print("=" * 60)
    if tag_name:
        print(f"创建标签: {tag_name}")
    else:
        print("列出所有标签")
    print("=" * 60)
    
    if tag_name:
        if message:
            code, _, stderr = run_git_command(['tag', '-a', tag_name, '-m', message])
        else:
            code, _, stderr = run_git_command(['tag', tag_name])
        if code == 0:
            print(f"✅ 标签 {tag_name} 创建成功")
            return True
        else:
            print(f"❌ 创建失败: {stderr}")
            return False
    else:
        code, stdout, stderr = run_git_command(['tag', '-l'])
        if code == 0:
            if stdout.strip():
                print(stdout)
            else:
                print("没有标签")
            return True
        else:
            print(f"错误: {stderr}")
            return False


def cmd_tag_delete(tag_name):
    """删除标签"""
    print("=" * 60)
    print(f"删除标签: {tag_name}")
    print("=" * 60)
    code, _, stderr = run_git_command(['tag', '-d', tag_name])
    if code == 0:
        print(f"✅ 标签 {tag_name} 已删除")
        return True
    else:
        print(f"❌ 删除失败: {stderr}")
        return False


# ── 暂存工作区（Stash）──
def cmd_stash(message=None):
    """暂存工作区变更"""
    print("=" * 60)
    print("暂存工作区变更")
    print("=" * 60)
    
    if message:
        code, _, stderr = run_git_command(['stash', 'push', '-m', message])
    else:
        code, _, stderr = run_git_command(['stash'])
    
    if code == 0:
        print("✅ 工作区变更已暂存")
        return True
    else:
        print(f"❌ 暂存失败: {stderr}")
        return False


def cmd_stash_pop():
    """恢复暂存的变更"""
    print("=" * 60)
    print("恢复暂存的变更")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['stash', 'pop'])
    if code == 0:
        print("✅ 已恢复暂存的变更")
        print(stdout)
        return True
    else:
        print(f"❌ 恢复失败: {stderr}")
        if "CONFLICT" in stderr.upper():
            print("提示: 存在冲突，请手动解决")
        return False


def cmd_stash_list():
    """列出暂存的变更"""
    print("=" * 60)
    print("暂存列表")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['stash', 'list'])
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有暂存的变更")
        return True
    else:
        print(f"错误: {stderr}")
        return False


def cmd_stash_drop(index=None):
    """删除暂存"""
    print("=" * 60)
    print("删除暂存")
    print("=" * 60)
    
    if index:
        code, _, stderr = run_git_command(['stash', 'drop', f'stash@{{{index}}}'])
    else:
        code, _, stderr = run_git_command(['stash', 'drop'])
    
    if code == 0:
        print("✅ 暂存已删除")
        return True
    else:
        print(f"❌ 删除失败: {stderr}")
        return False


# ── 分支合并 ──
def cmd_merge(branch_name):
    """合并指定分支"""
    print("=" * 60)
    print(f"合并分支: {branch_name}")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['merge', branch_name])
    if code == 0:
        print(f"✅ 分支 {branch_name} 合并成功")
        print(stdout)
        return True
    else:
        error_msg = stderr.strip()
        print(f"❌ 合并失败: {error_msg}")
        if "CONFLICT" in error_msg.upper():
            print("提示: 存在合并冲突，请手动解决后执行 git add 和 git commit")
        return False


# ── 提交详情 ──
def cmd_show(commit_ref=None):
    """查看提交详情"""
    print("=" * 60)
    print(f"提交详情: {commit_ref or '最新提交'}")
    print("=" * 60)
    
    if commit_ref:
        code, stdout, stderr = run_git_command(['show', commit_ref])
    else:
        code, stdout, stderr = run_git_command(['show'])
    
    if code == 0:
        print(stdout)
        return True
    else:
        print(f"错误: {stderr}")
        return False


# ── 撤销提交 ──
def cmd_revert(commit_ref):
    """撤销指定提交（创建新提交）"""
    print("=" * 60)
    print(f"撤销提交: {commit_ref}")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['revert', '--no-edit', commit_ref])
    if code == 0:
        print(f"✅ 已撤销提交 {commit_ref}")
        print(stdout)
        return True
    else:
        error_msg = stderr.strip()
        print(f"❌ 撤销失败: {error_msg}")
        if "CONFLICT" in error_msg.upper():
            print("提示: 存在冲突，请手动解决")
        return False


# ── 分支列表 ──
def cmd_branch_list():
    """列出所有分支"""
    print("=" * 60)
    print("分支列表")
    print("=" * 60)
    code, stdout, stderr = run_git_command(['branch', '-a'])
    if code == 0:
        if stdout.strip():
            print(stdout)
        else:
            print("没有分支")
        return True
    else:
        print(f"错误: {stderr}")
        return False


def main():
    parser = argparse.ArgumentParser(
        description='Git 通用操作工具（跨平台）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
完整工作流示例（跨平台安全）:
  # 查看状态和建议
  python scripts/git_operations.py --suggest
  
  # 基础操作（分步执行）
  python scripts/git_operations.py --stage file1.py file2.py
  python scripts/git_operations.py --commit "feat: 添加功能"
  python scripts/git_operations.py --push-safe
  
  # 组合操作（一键完成，推荐）
  python scripts/git_operations.py --commit-all "feat: 添加功能"  # 自动暂存+提交
  python scripts/git_operations.py --push-all "feat: 添加功能"     # 自动暂存+提交+推送
  
  # 子模块操作（指定工作目录）
  python scripts/git_operations.py --cwd ../other-repo --status
  python scripts/git_operations.py --cwd ../other-repo --push-all "fix: ..."
  
  # 其他操作
  python scripts/git_operations.py --init                          # 初始化仓库
  python scripts/git_operations.py --log 5                         # 查看最近5次提交
  
运行平台: {}
        """.format(get_platform_name()))
    
    # 工作目录
    parser.add_argument('--cwd', type=str, default='.', help='指定 Git 工作目录（默认当前目录，用于子模块管理）')
    
    # 基础操作
    parser.add_argument('--status', action='store_true', help='检查 Git 状态')
    parser.add_argument('--suggest', action='store_true', help='列出可暂存/提交的文件')
    parser.add_argument('--stage', type=str, nargs='+', metavar='FILE', help='暂存指定文件 + 自动敏感信息扫描')
    parser.add_argument('--commit', type=str, metavar='MSG', help='提交已暂存的变更（需提供提交信息）')
    parser.add_argument('--push', action='store_true', help='推送到远程')
    parser.add_argument('--push-safe', action='store_true', help='安全推送（自动 pull --rebase 处理非快进拒绝）')
    parser.add_argument('--pull', action='store_true', help='拉取最新变更')
    parser.add_argument('--branch', type=str, metavar='NAME', help='创建并切换到新分支')
    parser.add_argument('--checkout', type=str, metavar='BRANCH', help='切换到指定分支')
    parser.add_argument('--branch-list', action='store_true', help='列出所有分支')
    parser.add_argument('--log', type=int, nargs='?', const=3, metavar='N', help='查看最近 N 次提交（默认 3）')
    parser.add_argument('--amend', type=str, metavar='MSG', help='修改最后一次提交信息')
    parser.add_argument('--check-sensitive', action='store_true', help='扫描已暂存文件中的敏感信息')
    parser.add_argument('--init', action='store_true', help='初始化 Git 仓库（设置默认分支为 main）')
    
    # 差异查看
    parser.add_argument('--diff', action='store_true', help='查看工作区差异（未暂存的变更）')
    parser.add_argument('--diff-staged', action='store_true', help='查看暂存区差异（已暂存待提交）')
    
    # 重置操作
    parser.add_argument('--reset', type=str, nargs='*', metavar='FILE', help='取消暂存指定文件（无参数则取消所有）')
    parser.add_argument('--reset-hard', action='store_true', help='⚠️ 丢弃所有未提交变更（危险操作）')
    
    # 远程操作
    parser.add_argument('--fetch', action='store_true', help='获取远程更新（不合并）')
    parser.add_argument('--remote-add', type=str, nargs=2, metavar=('NAME', 'URL'), help='添加远程仓库')
    parser.add_argument('--remote-list', action='store_true', help='列出远程仓库')
    
    # 标签管理
    parser.add_argument('--tag-list', action='store_true', help='列出所有标签')
    parser.add_argument('--tag', type=str, metavar='NAME', help='创建标签')
    parser.add_argument('--tag-msg', type=str, metavar='MSG', help='标签注释消息（配合 --tag 使用）')
    parser.add_argument('--tag-delete', type=str, metavar='NAME', help='删除标签')
    
    # 暂存工作区（Stash）
    parser.add_argument('--stash', action='store_true', help='暂存工作区变更')
    parser.add_argument('--stash-msg', type=str, metavar='MSG', help='暂存消息（配合 --stash 使用）')
    parser.add_argument('--stash-pop', action='store_true', help='恢复暂存的变更')
    parser.add_argument('--stash-list', action='store_true', help='列出暂存的变更')
    parser.add_argument('--stash-drop', type=int, nargs='?', const=None, metavar='N', help='删除暂存（无参数则删除最新）')
    
    # 分支合并
    parser.add_argument('--merge', type=str, metavar='BRANCH', help='合并指定分支')
    
    # 提交详情
    parser.add_argument('--show', type=str, nargs='?', const=None, metavar='COMMIT', help='查看提交详情（无参数则查看最新）')
    
    # 撤销提交
    parser.add_argument('--revert', type=str, metavar='COMMIT', help='撤销指定提交（创建新提交）')
    
    # 组合操作（跨平台安全，推荐）
    parser.add_argument('--commit-all', type=str, metavar='MSG', 
                        help='[组合操作] 自动暂存所有修改 + 敏感信息扫描 + 提交（跨平台安全）')
    parser.add_argument('--push-all', type=str, metavar='MSG', 
                        help='[组合操作] 自动暂存 + 敏感信息扫描 + 提交 + 安全推送（完整工作流）')

    args = parser.parse_args()

    # 无参数 → 显示帮助
    has_action = any([
        args.status, args.suggest, args.stage, args.commit,
        args.push, args.push_safe, args.pull, args.branch, args.checkout, args.branch_list,
        args.log is not None, args.amend, args.check_sensitive,
        args.init, args.commit_all, args.push_all,
        args.diff, args.diff_staged,
        args.reset is not None, args.reset_hard,
        args.fetch, args.remote_add, args.remote_list,
        args.tag, args.tag_list, args.tag_delete,
        args.stash, args.stash_pop, args.stash_list, args.stash_drop is not None,
        args.merge, args.show is not None, args.revert
    ])
    if not has_action:
        parser.print_help()
        return 0

    # 设置默认工作目录
    global _DEFAULT_CWD
    if args.cwd != '.':
        valid, msg = validate_file_path(args.cwd)
        if not valid:
            print(f"❌ --cwd 路径无效: {msg}")
            return 1
        _DEFAULT_CWD = os.path.abspath(args.cwd)
    else:
        _DEFAULT_CWD = None

    success = True

    # 基础操作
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
    if args.checkout:
        success = success and cmd_checkout(args.checkout)
    if args.branch:
        success = success and cmd_branch(args.branch)
    if args.branch_list:
        success = success and cmd_branch_list()
    if args.log is not None:
        success = success and cmd_log(args.log)
    if args.amend:
        success = success and cmd_amend(args.amend)
    if args.init:
        success = success and cmd_init()
    
    # 差异查看
    if args.diff:
        success = success and cmd_diff()
    if args.diff_staged:
        success = success and cmd_diff_staged()
    
    # 重置操作
    if args.reset is not None:
        success = success and cmd_reset(args.reset if args.reset else None)
    if args.reset_hard:
        success = success and cmd_reset_hard()
    
    # 远程操作
    if args.fetch:
        success = success and cmd_fetch()
    if args.remote_add:
        success = success and cmd_remote_add(args.remote_add[0], args.remote_add[1])
    if args.remote_list:
        success = success and cmd_remote_list()
    
    # 标签管理
    if args.tag_list:
        success = success and cmd_tag(None)
    if args.tag:
        success = success and cmd_tag(args.tag, args.tag_msg)
    if args.tag_delete:
        success = success and cmd_tag_delete(args.tag_delete)
    
    # 暂存工作区（Stash）
    if args.stash:
        success = success and cmd_stash(args.stash_msg)
    if args.stash_pop:
        success = success and cmd_stash_pop()
    if args.stash_list:
        success = success and cmd_stash_list()
    if args.stash_drop is not None:
        success = success and cmd_stash_drop(args.stash_drop)
    
    # 分支合并
    if args.merge:
        success = success and cmd_merge(args.merge)
    
    # 提交详情
    if args.show is not None:
        success = success and cmd_show(args.show)
    
    # 撤销提交
    if args.revert:
        success = success and cmd_revert(args.revert)
    
    # 组合操作（跨平台安全）
    if args.commit_all:
        success = success and cmd_commit_all(args.commit_all)
    if args.push_all:
        success = success and cmd_push_all(args.push_all)

    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
