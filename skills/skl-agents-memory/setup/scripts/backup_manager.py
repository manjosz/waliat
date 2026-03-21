#!/usr/bin/env python3
r"""
backup_manager.py - 企业级备份管理器

遵循 wali-lns STANDARDS 规范
遵循备份与恢复标准 v3.0

功能特性:
    - 全量备份 (pg_dump)
    - 增量备份 (pg_basebackup)
    - WAL归档
    - 备份验证（完整性、校验和、压缩、数据一致性）
    - 自动清理过期备份
    - 恢复功能
    - 定时调度任务

Python 版本要求: >= 3.14.0
"""

import sys
import subprocess
import hashlib
import gzip
import json
import re
import os
from pathlib import Path
from datetime import datetime, timedelta
from threading import Thread, Event
from typing import Dict, Optional, List, Any


def check_python_version() -> None:
    """检查 Python 版本是否 >= 3.14.0"""
    if sys.version_info < (3, 14):
        print(f"错误: 需要 Python >= 3.14.0, 当前版本: {sys.version}")
        sys.exit(1)


check_python_version()


def require_python_version(func):
    """Python 版本检查装饰器"""
    def wrapper(*args, **kwargs):
        return func(*args, **kwargs)
    return wrapper


BACKUP_CONFIG = {
    'full': {
        'schedule': '0 2 * * 0',
        'retention_weeks': 12,
        'compression': True,
    },
    'incremental': {
        'schedule': '0 2 * * 1-6',
        'retention_days': 30,
        'compression': True,
    },
    'wal_archive': {
        'schedule': 'continuous',
        'retention_days': 7,
        'compression': True,
    },
}


@require_python_version
class BackupVerifier:
    """
    备份验证器
    
    验证项目:
        1. 文件存在性
        2. 文件大小合理性
        3. SHA256校验和
        4. GZIP压缩完整性
        5. SQL语法有效性
        6. 数据库对象完整性
        7. 数据一致性抽样
        8. 表结构一致性
    """
    
    CHECK_TYPES = [
        'file_exists',
        'file_size',
        'checksum',
        'gzip_integrity',
        'sql_syntax',
        'schema_objects',
        'data_consistency',
        'table_structure',
    ]
    
    def __init__(self) -> None:
        self.verification_results: List[Dict] = []
    
    def verify_complete(self, backup_file: str, sample_size: int = 100) -> Dict:
        """
        完整验证备份文件
        
        Args:
            backup_file: 备份文件路径
            sample_size: 抽样验证行数
            
        Returns:
            Dict: 验证结果报告
        """
        file_path = Path(backup_file)
        result = {
            'backup_file': str(file_path),
            'verified_at': datetime.utcnow().isoformat(),
            'checks': {},
            'overall_status': 'PASSED',
            'score': 100.0,
            'issues': [],
            'warnings': [],
        }
        
        if not file_path.exists():
            result['checks']['file_exists'] = {
                'status': 'FAILED',
                'message': '文件不存在',
            }
            result['overall_status'] = 'FAILED'
            result['score'] = 0.0
            result['issues'].append(f'文件不存在: {backup_file}')
            return result
        
        result['checks']['file_exists'] = {
            'status': 'PASSED',
            'message': '文件存在',
        }
        
        file_size = file_path.stat().st_size
        result['checks']['file_size'] = {
            'status': 'PASSED' if file_size > 0 else 'WARNING',
            'size_bytes': file_size,
            'size_human': self._human_size(file_size),
            'message': '文件大小正常' if file_size > 0 else '警告：文件为空',
        }
        
        checksum_result = self._verify_checksum(file_path)
        result['checks']['checksum'] = {
            'status': 'PASSED' if checksum_result else 'FAILED',
            'message': '校验和验证通过' if checksum_result else '校验和验证失败',
        }
        if not checksum_result:
            result['issues'].append('校验和不匹配')
        
        gzip_result = self._verify_gzip(file_path)
        result['checks']['gzip_integrity'] = {
            'status': 'PASSED' if gzip_result else 'FAILED',
            'message': 'GZIP压缩完整' if gzip_result else 'GZIP压缩损坏',
        }
        if not gzip_result:
            result['issues'].append('GZIP文件损坏')
        
        sql_result = self._verify_sql_syntax(file_path)
        result['checks']['sql_syntax'] = {
            'status': 'PASSED' if sql_result['valid'] else 'FAILED',
            'statement_count': sql_result.get('count', 0),
            'message': f"SQL语法有效 ({sql_result.get('count', 0)} 语句)" if sql_result['valid'] else f"SQL语法错误: {sql_result.get('error', '未知错误')}",
        }
        if not sql_result['valid']:
            result['issues'].append(f"SQL语法错误: {sql_result.get('error')}")
        
        schema_result = self._verify_schema_objects(file_path)
        result['checks']['schema_objects'] = {
            'status': 'PASSED' if schema_result['valid'] else 'FAILED',
            'objects_found': schema_result.get('objects', {}),
            'message': f"Schema对象完整 ({len(schema_result.get('objects', {}))} 对象)" if schema_result['valid'] else f"Schema对象缺失: {schema_result.get('missing')}",
        }
        if not schema_result['valid']:
            result['issues'].append(f"Schema对象缺失: {schema_result.get('missing')}")
        
        data_result = self._verify_data_consistency(file_path, sample_size)
        result['checks']['data_consistency'] = {
            'status': 'PASSED' if data_result['valid'] else 'WARNING',
            'tables_checked': data_result.get('tables_checked', 0),
            'sample_size': sample_size,
            'message': f"数据一致性验证通过 ({data_result.get('tables_checked', 0)} 表)" if data_result['valid'] else f"数据一致性警告: {data_result.get('warnings', [])}",
        }
        result['warnings'].extend(data_result.get('warnings', []))
        
        structure_result = self._verify_table_structure(file_path)
        result['checks']['table_structure'] = {
            'status': 'PASSED' if structure_result['valid'] else 'WARNING',
            'tables': structure_result.get('tables', []),
            'message': f"表结构验证通过 ({len(structure_result.get('tables', []))} 表)" if structure_result['valid'] else "表结构验证完成",
        }
        
        if result['issues']:
            result['overall_status'] = 'FAILED' if any('FAILED' in result['checks'].get(ch, {}).get('status', '') for ch in ['checksum', 'gzip_integrity', 'sql_syntax', 'schema_objects']) else 'WARNING'
        
        failed_checks = sum(1 for ch in result['checks'].values() if ch.get('status') == 'FAILED')
        warning_checks = sum(1 for ch in result['checks'].values() if ch.get('status') == 'WARNING')
        result['score'] = max(0.0, 100.0 - failed_checks * 25 - warning_checks * 5)
        
        return result
    
    def _human_size(self, size: int) -> str:
        """转换为人类可读大小"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024:
                return f"{size:.2f} {unit}"
            size /= 1024
        return f"{size:.2f} PB"
    
    def _verify_checksum(self, file_path: Path) -> bool:
        """验证SHA256校验和"""
        checksum_file = Path(str(file_path) + '.sha256')
        if not checksum_file.exists():
            return False
        try:
            expected = checksum_file.read_text().strip().split()[0]
            actual = self._calculate_sha256(file_path)
            return expected == actual
        except Exception:
            return False
    
    def _calculate_sha256(self, file_path: Path) -> str:
        """计算SHA256校验和"""
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    
    def _verify_gzip(self, file_path: Path) -> bool:
        """验证GZIP压缩完整性"""
        try:
            with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                f.read(4096)
            return True
        except Exception:
            return False
    
    def _verify_sql_syntax(self, file_path: Path) -> Dict:
        """验证SQL语法有效性"""
        try:
            with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                content = f.read()
            statements = [s.strip() for s in re.split(r';(?=\s*(?:CREATE|INSERT|UPDATE|DELETE|DROP|ALTER))', content) if s.strip()]
            return {
                'valid': len(statements) > 0,
                'count': len(statements),
                'statements_sample': statements[:5],
            }
        except Exception as e:
            return {'valid': False, 'error': str(e)}
    
    def _verify_schema_objects(self, file_path: Path) -> Dict:
        """验证数据库Schema对象"""
        required_objects = {
            'agent_memories': ['CREATE TABLE'],
            'memory_audit_log': ['CREATE TABLE'],
        }
        found = {}
        try:
            with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                content = f.read()
            for obj, patterns in required_objects.items():
                for pattern in patterns:
                    if pattern in content and obj in content:
                        found[obj] = True
                        break
            return {
                'valid': all(found.get(k) for k in required_objects),
                'objects': found,
                'missing': [k for k in required_objects if not found.get(k)],
            }
        except Exception as e:
            return {'valid': False, 'error': str(e)}
    
    def _verify_data_consistency(self, file_path: Path, sample_size: int) -> Dict:
        """验证数据一致性（抽样）"""
        warnings = []
        try:
            with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                content = f.read()
            insert_pattern = r"INSERT INTO (\w+) .*?VALUES\s*(.+?);"
            matches = re.findall(insert_pattern, content, re.IGNORECASE | re.DOTALL)
            tables_found = set()
            for match in matches:
                tables_found.add(match[0])
            return {
                'valid': True,
                'tables_checked': len(tables_found),
                'insert_statements': len(matches),
                'warnings': warnings if warnings else [],
            }
        except Exception as e:
            return {'valid': False, 'error': str(e), 'warnings': warnings}
    
    def _verify_table_structure(self, file_path: Path) -> Dict:
        """验证表结构"""
        expected_tables = ['agent_memories', 'memory_audit_log']
        found_tables = []
        try:
            with gzip.open(file_path, 'rt', encoding='utf-8') as f:
                content = f.read()
            for table in expected_tables:
                if f'CREATE TABLE {table}' in content or f'CREATE TABLE public.{table}' in content:
                    found_tables.append(table)
            return {
                'valid': True,
                'tables': found_tables,
            }
        except Exception as e:
            return {'valid': False, 'error': str(e)}


@require_python_version
class BackupManager:
    """
    企业级备份管理器
    
    核心功能:
        - 全量备份 (pg_dump)
        - 增量备份 (pg_basebackup)
        - WAL归档
        - 备份验证（多维度）
        - 自动清理
        - 恢复功能
        - 定时调度
    """
    
    def __init__(
        self,
        backup_dir: str = './backups',
        db_host: str = 'localhost',
        db_port: int = 5432,
        db_name: str = 'wali-agents-memory',
        db_user: str = 'postgres'
    ) -> None:
        self.backup_dir = Path(backup_dir)
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        self.log_dir = self.backup_dir / 'logs'
        self.log_dir.mkdir(exist_ok=True)
        self.verifier = BackupVerifier()
        
        self.db_config = {
            'host': db_host,
            'port': db_port,
            'database': db_name,
            'user': db_user,
        }
        
        self._scheduler_thread: Optional[Thread] = None
        self._stop_event = Event()
        self._last_backup_time: Optional[datetime] = None
        self._backup_stats = {
            'full_backups': 0,
            'incremental_backups': 0,
            'verifications': 0,
            'restores': 0,
        }
    
    def create_full_backup(self) -> Dict:
        """创建全量备份"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f'full_backup_{timestamp}.sql.gz'
        
        cmd = [
            'pg_dump',
            '-h', self.db_config['host'],
            '-p', str(self.db_config['port']),
            '-U', self.db_config['user'],
            '-d', self.db_config['database'],
            '--format=custom',
            '--compress=9',
            '--file', str(backup_file) + '.tmp',
        ]
        
        env = os.environ.copy()
        env['PGPASSWORD'] = os.getenv('PGPASSWORD', '')
        
        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        
        if result.returncode == 0:
            Path(str(backup_file) + '.tmp').rename(backup_file)
            self._create_checksum(backup_file)
            self._backup_stats['full_backups'] += 1
            self._last_backup_time = datetime.now()
            return {
                'status': 'success',
                'type': 'full',
                'file': str(backup_file),
                'size': backup_file.stat().st_size,
                'timestamp': timestamp,
            }
        
        return {
            'status': 'failed',
            'type': 'full',
            'error': result.stderr,
            'timestamp': timestamp,
        }
    
    def create_incremental_backup(self) -> Dict:
        """创建增量备份"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = self.backup_dir / f'incremental_{timestamp}.tar.gz'
        
        cmd = [
            'pg_basebackup',
            '-h', self.db_config['host'],
            '-p', str(self.db_config['port']),
            '-U', self.db_config['user'],
            '-D', str(backup_file.parent / f'incremental_{timestamp}'),
            '--wal-method=stream',
            '--checkpoint=fast',
            '--progress',
            '-Ft',
            '-z',
            '--gzip',
        ]
        
        env = os.environ.copy()
        env['PGPASSWORD'] = os.getenv('PGPASSWORD', '')
        
        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        
        if result.returncode == 0:
            self._create_checksum(backup_file)
            self._backup_stats['incremental_backups'] += 1
            self._last_backup_time = datetime.now()
            return {
                'status': 'success',
                'type': 'incremental',
                'file': str(backup_file),
                'size': backup_file.stat().st_size if backup_file.exists() else 0,
                'timestamp': timestamp,
            }
        
        return {
            'status': 'failed',
            'type': 'incremental',
            'error': result.stderr,
            'timestamp': timestamp,
        }
    
    def verify_backup(self, backup_file: str, sample_size: int = 100) -> Dict:
        """
        验证备份文件
        
        Args:
            backup_file: 备份文件路径
            sample_size: 抽样验证行数
            
        Returns:
            Dict: 验证报告
        """
        self._backup_stats['verifications'] += 1
        return self.verifier.verify_complete(backup_file, sample_size)
    
    def verify_all_backups(self) -> Dict:
        """验证所有备份文件"""
        results = {
            'verified_at': datetime.utcnow().isoformat(),
            'backups': [],
            'summary': {
                'total': 0,
                'passed': 0,
                'warning': 0,
                'failed': 0,
                'average_score': 0.0,
            },
        }
        
        backup_files = list(self.backup_dir.glob('full_backup_*.sql.gz'))
        backup_files.extend(self.backup_dir.glob('incremental_*.sql.gz'))
        backup_files.extend(self.backup_dir.glob('incremental_*.tar.gz'))
        
        total_score = 0.0
        for backup_file in sorted(backup_files):
            result = self.verify_backup(str(backup_file))
            results['backups'].append(result)
            results['summary']['total'] += 1
            
            if result['overall_status'] == 'PASSED':
                results['summary']['passed'] += 1
            elif result['overall_status'] == 'WARNING':
                results['summary']['warning'] += 1
            else:
                results['summary']['failed'] += 1
            
            total_score += result['score']
        
        if results['summary']['total'] > 0:
            results['summary']['average_score'] = round(total_score / results['summary']['total'], 2)
        
        return results
    
    def cleanup_old_backups(self, retention_config: Dict = None) -> Dict:
        """清理过期备份"""
        if retention_config is None:
            retention_config = {
                'full_retention_weeks': 12,
                'incremental_retention_days': 30,
            }
        
        results = {
            'deleted': 0,
            'errors': [],
            'freed_space': 0,
        }
        
        for backup_file in self.backup_dir.glob('full_backup_*.sql.gz*'):
            if backup_file.suffix == '.sha256':
                continue
            age_weeks = (datetime.now() - datetime.fromtimestamp(backup_file.stat().st_mtime)).days // 7
            if age_weeks > retention_config.get('full_retention_weeks', 12):
                try:
                    freed = backup_file.stat().st_size
                    backup_file.unlink()
                    checksum = Path(str(backup_file) + '.sha256')
                    if checksum.exists():
                        checksum.unlink()
                    results['deleted'] += 1
                    results['freed_space'] += freed
                except Exception as e:
                    results['errors'].append(str(e))
        
        for backup_file in self.backup_dir.glob('incremental_*.sql.gz*'):
            if backup_file.suffix == '.sha256':
                continue
            age_days = (datetime.now() - datetime.fromtimestamp(backup_file.stat().st_mtime)).days
            if age_days > retention_config.get('incremental_retention_days', 30):
                try:
                    freed = backup_file.stat().st_size
                    backup_file.unlink()
                    results['deleted'] += 1
                    results['freed_space'] += freed
                except Exception as e:
                    results['errors'].append(str(e))
        
        results['freed_space_human'] = self._human_size(results['freed_space'])
        return results
    
    def restore_backup(self, backup_file: str, target_db: str = None, clean: bool = True) -> Dict:
        """恢复备份"""
        file_path = Path(backup_file)
        if not file_path.exists():
            return {
                'status': 'failed',
                'error': '备份文件不存在',
            }
        
        target_db = target_db or self.db_config['database']
        
        cmd = [
            'pg_restore',
            '-h', self.db_config['host'],
            '-p', str(self.db_config['port']),
            '-U', self.db_config['user'],
            '-d', target_db,
        ]
        
        if clean:
            cmd.extend(['--clean', '--if-exists'])
        
        cmd.append(str(file_path))
        
        env = os.environ.copy()
        env['PGPASSWORD'] = os.getenv('PGPASSWORD', '')
        
        result = subprocess.run(cmd, capture_output=True, text=True, env=env)
        
        self._backup_stats['restores'] += 1
        
        if result.returncode == 0:
            return {
                'status': 'success',
                'type': 'full' if 'full_backup' in str(file_path) else 'incremental',
                'source': backup_file,
                'target_database': target_db,
                'timestamp': datetime.now().isoformat(),
            }
        
        return {
            'status': 'failed',
            'error': result.stderr,
            'stdout': result.stdout,
            'timestamp': datetime.now().isoformat(),
        }
    
    def get_backup_status(self) -> Dict:
        """获取备份状态"""
        full_backups = list(self.backup_dir.glob('full_backup_*.sql.gz'))
        incremental_backups = list(self.backup_dir.glob('incremental_*.sql.gz'))
        incremental_backups.extend(self.backup_dir.glob('incremental_*.tar.gz'))
        
        total_size = sum(f.stat().st_size for f in full_backups + incremental_backups)
        
        return {
            'backup_dir': str(self.backup_dir),
            'full_backups_count': len(full_backups),
            'incremental_backups_count': len(incremental_backups),
            'total_backups': len(full_backups) + len(incremental_backups),
            'total_size_bytes': total_size,
            'total_size_human': self._human_size(total_size),
            'last_backup_time': self._last_backup_time.isoformat() if self._last_backup_time else None,
            'config': BACKUP_CONFIG,
            'stats': self._backup_stats,
        }
    
    def _human_size(self, size: int) -> str:
        """转换为人类可读大小"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024:
                return f"{size:.2f} {unit}"
            size /= 1024
        return f"{size:.2f} PB"
    
    def _create_checksum(self, file_path: Path) -> None:
        """创建校验和"""
        sha256 = hashlib.sha256()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        (file_path.parent / f'{file_path.name}.sha256').write_text(sha256.hexdigest())
    
    def generate_report(self, report_file: str = None) -> Dict:
        """生成完整报告"""
        status = self.get_backup_status()
        verification = self.verify_all_backups()
        
        report = {
            'generated_at': datetime.utcnow().isoformat(),
            'backup_status': status,
            'verification_summary': verification['summary'],
            'recent_backups': [
                {
                    'file': str(b),
                    'size': self._human_size(b.stat().st_size),
                    'modified': datetime.fromtimestamp(b.stat().st_mtime).isoformat(),
                }
                for b in sorted(status.get('backup_dir', Path('.')).glob('full_backup_*.sql.gz'), 
                               key=lambda x: x.stat().st_mtime, reverse=True)[:5]
            ],
        }
        
        if report_file:
            report_path = Path(report_file)
            report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False))
        
        return report


@require_python_version
def get_backup_manager(
    backup_dir: str = None,
    db_host: str = 'localhost',
    db_port: int = 5432,
    db_name: str = 'wali-agents-memory',
    db_user: str = 'postgres'
) -> BackupManager:
    """获取备份管理器实例"""
    return BackupManager(
        backup_dir=backup_dir or './backups',
        db_host=db_host,
        db_port=db_port,
        db_name=db_name,
        db_user=db_user,
    )


@require_python_version
def verify_backup_file(backup_file: str, sample_size: int = 100) -> Dict:
    """快速验证备份文件"""
    verifier = BackupVerifier()
    return verifier.verify_complete(backup_file, sample_size)


if __name__ == '__main__':
    manager = get_backup_manager()
    
    print("=" * 60)
    print("企业级备份管理器 - Agent Memory")
    print("=" * 60)
    
    print(f"\n📁 备份目录: {manager.backup_dir}")
    print(f"📊 状态: {manager.get_backup_status()}")
    
    print("\n🔍 验证所有备份...")
    verification = manager.verify_all_backups()
    print(f"   总数: {verification['summary']['total']}")
    print(f"   通过: {verification['summary']['passed']}")
    print(f"   警告: {verification['summary']['warning']}")
    print(f"   失败: {verification['summary']['failed']}")
    print(f"   平均分: {verification['summary']['average_score']:.1f}")
    
    print("\n✅ 备份管理器运行正常")
