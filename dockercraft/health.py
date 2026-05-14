"""
Health Check Module - Container health diagnostics and scoring
健康检查模块 - 容器健康度诊断与评分
"""

import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class HealthScore:
    """健康评分结果"""
    container_id: str
    container_name: str
    overall_score: int  # 0-100
    status: str  # healthy, warning, critical
    checks: Dict[str, Any]
    recommendations: List[str]


class HealthChecker:
    """容器健康检查器"""
    
    # 健康评分阈值
    HEALTHY_THRESHOLD = 80
    WARNING_THRESHOLD = 50
    
    # 重启次数警告阈值
    RESTART_WARNING = 3
    RESTART_CRITICAL = 10
    
    # 日志错误关键词
    ERROR_PATTERNS = [
        r'error', r'exception', r'fatal', r'failed', r'crash',
        r'oom', r'out of memory', r'killed', r'segmentation fault',
        r'connection refused', r'timeout', r'permission denied'
    ]
    
    def __init__(self, docker_client):
        self.client = docker_client
    
    def check_container(self, container_id: str) -> HealthScore:
        """对单个容器进行健康检查"""
        # 获取容器详细信息
        inspect_data = self.client.inspect_container(container_id)
        
        if not inspect_data:
            return HealthScore(
                container_id=container_id,
                container_name="Unknown",
                overall_score=0,
                status="critical",
                checks={},
                recommendations=["无法获取容器信息，容器可能已被删除"]
            )
        
        name = inspect_data.get("Name", "Unknown").lstrip("/")
        state = inspect_data.get("State", {})
        config = inspect_data.get("Config", {})
        host_config = inspect_data.get("HostConfig", {})
        
        checks = {}
        recommendations = []
        
        # 1. 运行状态检查 (权重: 30%)
        status_check = self._check_running_state(state)
        checks["running_state"] = status_check
        
        # 2. 重启策略检查 (权重: 20%)
        restart_check = self._check_restart_policy(state, host_config)
        checks["restart_policy"] = restart_check
        
        # 3. 资源限制检查 (权重: 20%)
        resource_check = self._check_resource_limits(host_config)
        checks["resource_limits"] = resource_check
        
        # 4. 健康检查配置 (权重: 15%)
        health_config_check = self._check_health_config(config, state)
        checks["health_config"] = health_config_check
        
        # 5. 日志错误检查 (权重: 15%)
        log_check = self._check_logs(container_id)
        checks["logs"] = log_check
        
        # 计算总分
        overall_score = self._calculate_score(checks)
        
        # 确定状态
        if overall_score >= self.HEALTHY_THRESHOLD:
            status = "healthy"
        elif overall_score >= self.WARNING_THRESHOLD:
            status = "warning"
        else:
            status = "critical"
        
        # 生成建议
        recommendations = self._generate_recommendations(checks, inspect_data)
        
        return HealthScore(
            container_id=container_id,
            container_name=name,
            overall_score=overall_score,
            status=status,
            checks=checks,
            recommendations=recommendations
        )
    
    def _check_running_state(self, state: Dict) -> Dict[str, Any]:
        """检查容器运行状态"""
        running = state.get("Running", False)
        exit_code = state.get("ExitCode", 0)
        error = state.get("Error", "")
        finished_at = state.get("FinishedAt", "")
        started_at = state.get("StartedAt", "")
        
        score = 100
        issues = []
        
        if not running:
            score = 0
            issues.append("容器未运行")
            if exit_code != 0:
                issues.append(f"异常退出，退出码: {exit_code}")
            if error:
                issues.append(f"错误信息: {error}")
        else:
            # 检查运行时间
            if started_at and started_at != "0001-01-01T00:00:00Z":
                try:
                    start_time = datetime.fromisoformat(started_at.replace("Z", "+00:00"))
                    uptime = datetime.now(start_time.tzinfo) - start_time
                    if uptime < timedelta(minutes=5):
                        issues.append("容器刚启动，建议观察")
                        score -= 10
                except:
                    pass
        
        return {
            "score": max(0, score),
            "running": running,
            "exit_code": exit_code,
            "error": error,
            "issues": issues
        }
    
    def _check_restart_policy(self, state: Dict, host_config: Dict) -> Dict[str, Any]:
        """检查重启策略和重启次数"""
        restart_count = state.get("RestartCount", 0)
        restart_policy = host_config.get("RestartPolicy", {})
        policy_name = restart_policy.get("Name", "no")
        
        score = 100
        issues = []
        
        if restart_count >= self.RESTART_CRITICAL:
            score = 20
            issues.append(f"严重：容器已重启 {restart_count} 次，可能存在严重问题")
        elif restart_count >= self.RESTART_WARNING:
            score = 60
            issues.append(f"警告：容器已重启 {restart_count} 次")
        
        if policy_name == "no":
            score -= 10
            issues.append("未配置自动重启策略")
        elif policy_name == "always":
            score -= 5
            issues.append("使用always重启策略可能导致无限重启循环")
        
        return {
            "score": max(0, score),
            "restart_count": restart_count,
            "restart_policy": policy_name,
            "issues": issues
        }
    
    def _check_resource_limits(self, host_config: Dict) -> Dict[str, Any]:
        """检查资源限制配置"""
        memory_limit = host_config.get("Memory", 0)
        cpu_limit = host_config.get("CpuQuota", 0)
        cpu_period = host_config.get("CpuPeriod", 100000)
        
        score = 100
        issues = []
        
        if memory_limit == 0:
            score -= 30
            issues.append("未设置内存限制，可能导致宿主机内存耗尽")
        else:
            memory_mb = memory_limit / (1024 * 1024)
            if memory_mb < 64:
                score -= 10
                issues.append(f"内存限制过低 ({memory_mb:.0f}MB)，可能导致OOM")
        
        if cpu_limit == 0:
            score -= 20
            issues.append("未设置CPU限制")
        
        return {
            "score": max(0, score),
            "memory_limit": memory_limit,
            "cpu_limit": cpu_limit,
            "issues": issues
        }
    
    def _check_health_config(self, config: Dict, state: Dict) -> Dict[str, Any]:
        """检查健康检查配置"""
        health_config = config.get("Healthcheck", {})
        health_state = state.get("Health", {})
        
        score = 100
        issues = []
        
        if not health_config:
            score = 50
            issues.append("未配置健康检查")
        else:
            test = health_config.get("Test", [])
            interval = health_config.get("Interval", 30000000000)  # nanoseconds
            timeout = health_config.get("Timeout", 30000000000)
            retries = health_config.get("Retries", 3)
            
            # 检查健康状态
            if health_state:
                status = health_state.get("Status", "unknown")
                failing_streak = health_state.get("FailingStreak", 0)
                
                if status == "unhealthy":
                    score = 0
                    issues.append("健康检查状态为不健康")
                elif status == "starting":
                    score = 70
                    issues.append("容器正在启动中")
                
                if failing_streak > 0:
                    score -= failing_streak * 10
                    issues.append(f"连续 {failing_streak} 次健康检查失败")
        
        return {
            "score": max(0, score),
            "has_healthcheck": bool(health_config),
            "health_status": health_state.get("Status", "unknown") if health_state else "unknown",
            "issues": issues
        }
    
    def _check_logs(self, container_id: str) -> Dict[str, Any]:
        """检查容器日志中的错误"""
        try:
            logs = self.client.get_container_logs(container_id, tail=50)
        except Exception as e:
            return {
                "score": 50,
                "error_count": 0,
                "issues": [f"无法获取日志: {str(e)}"]
            }
        
        score = 100
        issues = []
        error_count = 0
        
        log_lines = logs.lower().split("\n")
        
        for pattern in self.ERROR_PATTERNS:
            matches = [line for line in log_lines if re.search(pattern, line)]
            if matches:
                error_count += len(matches)
        
        if error_count > 20:
            score = 20
            issues.append(f"发现大量错误 ({error_count}+)，建议立即检查")
        elif error_count > 10:
            score = 50
            issues.append(f"发现较多错误 ({error_count})，建议检查日志")
        elif error_count > 0:
            score = 80
            issues.append(f"发现少量错误 ({error_count})")
        
        return {
            "score": max(0, score),
            "error_count": error_count,
            "issues": issues
        }
    
    def _calculate_score(self, checks: Dict[str, Any]) -> int:
        """计算总体健康分数"""
        weights = {
            "running_state": 0.30,
            "restart_policy": 0.20,
            "resource_limits": 0.20,
            "health_config": 0.15,
            "logs": 0.15
        }
        
        total_score = 0
        for key, weight in weights.items():
            check = checks.get(key, {})
            score = check.get("score", 0)
            total_score += score * weight
        
        return int(total_score)
    
    def _generate_recommendations(self, checks: Dict[str, Any], 
                                  inspect_data: Dict) -> List[str]:
        """生成优化建议"""
        recommendations = []
        
        # 收集所有问题
        all_issues = []
        for check in checks.values():
            all_issues.extend(check.get("issues", []))
        
        # 去重并生成建议
        unique_issues = list(set(all_issues))
        
        for issue in unique_issues:
            if "未运行" in issue:
                recommendations.append("🔴 立即检查容器状态和日志，确认崩溃原因")
            elif "重启" in issue:
                recommendations.append("🟡 检查容器日志分析重启原因，考虑调整重启策略")
            elif "内存限制" in issue:
                recommendations.append("🟡 建议设置合理的内存限制，防止影响宿主机")
            elif "CPU限制" in issue:
                recommendations.append("💡 建议设置CPU限制，确保资源公平分配")
            elif "健康检查" in issue:
                recommendations.append("💡 建议配置健康检查，实现自动故障恢复")
            elif "错误" in issue:
                recommendations.append("🟡 检查应用程序日志，修复报告的错误")
        
        # 通用建议
        config = inspect_data.get("Config", {})
        if not config.get("Labels"):
            recommendations.append("💡 建议添加标签便于管理和识别")
        
        return recommendations[:5]  # 最多返回5条建议
    
    def batch_check(self, container_ids: Optional[List[str]] = None) -> List[HealthScore]:
        """批量检查容器健康度"""
        if container_ids is None:
            containers = self.client.list_containers(all_containers=True)
            container_ids = [c.id for c in containers]
        
        results = []
        for cid in container_ids:
            try:
                score = self.check_container(cid)
                results.append(score)
            except Exception as e:
                results.append(HealthScore(
                    container_id=cid,
                    container_name="Error",
                    overall_score=0,
                    status="critical",
                    checks={},
                    recommendations=[f"检查失败: {str(e)}"]
                ))
        
        return results
    
    def get_system_health_summary(self) -> Dict[str, Any]:
        """获取系统健康摘要"""
        scores = self.batch_check()
        
        total = len(scores)
        healthy = sum(1 for s in scores if s.status == "healthy")
        warning = sum(1 for s in scores if s.status == "warning")
        critical = sum(1 for s in scores if s.status == "critical")
        
        avg_score = sum(s.overall_score for s in scores) / total if total > 0 else 0
        
        return {
            "total_containers": total,
            "healthy": healthy,
            "warning": warning,
            "critical": critical,
            "average_score": round(avg_score, 1),
            "system_status": "healthy" if avg_score >= 80 else "warning" if avg_score >= 50 else "critical"
        }
