"""
Resource Optimizer Module - Docker resource optimization recommendations
资源优化模块 - Docker资源优化建议
"""

import re
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class OptimizationSuggestion:
    """优化建议"""
    category: str  # image, container, volume, network, system
    severity: str  # high, medium, low
    title: str
    description: str
    potential_savings: str
    action: str
    command: Optional[str] = None


@dataclass
class ResourceWaste:
    """资源浪费项"""
    type: str
    name: str
    size: str
    reason: str
    last_used: Optional[str] = None


class ResourceOptimizer:
    """Docker资源优化器"""
    
    # 未使用阈值（天）
    UNUSED_IMAGE_DAYS = 30
    UNUSED_VOLUME_DAYS = 30
    UNUSED_NETWORK_DAYS = 7
    
    # 悬空资源标识
    DANGLING_IMAGE = "<none>:<none>"
    
    def __init__(self, docker_client):
        self.client = docker_client
    
    def analyze(self) -> Dict[str, Any]:
        """全面分析并提供优化建议"""
        suggestions = []
        waste_items = []
        
        # 1. 分析镜像
        image_suggestions, image_waste = self._analyze_images()
        suggestions.extend(image_suggestions)
        waste_items.extend(image_waste)
        
        # 2. 分析容器
        container_suggestions, container_waste = self._analyze_containers()
        suggestions.extend(container_suggestions)
        waste_items.extend(container_waste)
        
        # 3. 分析卷
        volume_suggestions, volume_waste = self._analyze_volumes()
        suggestions.extend(volume_suggestions)
        waste_items.extend(volume_waste)
        
        # 4. 分析网络
        network_suggestions, network_waste = self._analyze_networks()
        suggestions.extend(network_suggestions)
        waste_items.extend(network_waste)
        
        # 5. 系统级建议
        system_suggestions = self._analyze_system()
        suggestions.extend(system_suggestions)
        
        # 计算潜在节省
        total_savings = self._calculate_savings(waste_items)
        
        # 按严重程度排序
        severity_order = {"high": 0, "medium": 1, "low": 2}
        suggestions.sort(key=lambda x: severity_order.get(x.severity, 3))
        
        return {
            "suggestions": suggestions,
            "waste_items": waste_items,
            "total_waste_items": len(waste_items),
            "estimated_savings": total_savings,
            "optimization_score": self._calculate_optimization_score(suggestions, waste_items)
        }
    
    def _analyze_images(self) -> Tuple[List[OptimizationSuggestion], List[ResourceWaste]]:
        """分析镜像优化空间"""
        suggestions = []
        waste = []
        
        try:
            images = self.client.list_images()
        except Exception:
            return suggestions, waste
        
        dangling_images = []
        unused_images = []
        large_images = []
        duplicate_images = {}
        
        for img in images:
            # 检查悬空镜像
            if img.repository == "<none>" or img.tag == "<none>":
                dangling_images.append(img)
                waste.append(ResourceWaste(
                    type="image",
                    name=img.short_id,
                    size=img.size,
                    reason="悬空镜像（无标签）"
                ))
                continue
            
            # 检查大镜像
            size_bytes = self._parse_size(img.size)
            if size_bytes > 1024 * 1024 * 1024:  # > 1GB
                large_images.append(img)
            
            # 检测重复镜像（不同标签）
            key = img.repository
            if key not in duplicate_images:
                duplicate_images[key] = []
            duplicate_images[key].append(img)
        
        # 生成建议
        if dangling_images:
            total_size = sum(self._parse_size(img.size) for img in dangling_images)
            suggestions.append(OptimizationSuggestion(
                category="image",
                severity="high",
                title=f"发现 {len(dangling_images)} 个悬空镜像",
                description="悬空镜像不再被任何容器引用，可以安全删除",
                potential_savings=self._format_size(total_size),
                action="清理悬空镜像",
                command="docker image prune -f"
            ))
        
        # 检查重复标签
        for repo, imgs in duplicate_images.items():
            if len(imgs) > 3:  # 同一仓库超过3个标签
                suggestions.append(OptimizationSuggestion(
                    category="image",
                    severity="low",
                    title=f"镜像 {repo} 有 {len(imgs)} 个标签",
                    description="建议清理旧版本标签，只保留最新2-3个版本",
                    potential_savings="未知",
                    action="手动删除旧版本",
                    command=f"docker rmi {repo}:<old-tag>"
                ))
        
        # 大镜像警告
        if large_images:
            suggestions.append(OptimizationSuggestion(
                category="image",
                severity="medium",
                title=f"发现 {len(large_images)} 个大体积镜像",
                description="大镜像会占用大量磁盘空间，建议使用多阶段构建优化",
                potential_savings="视优化程度而定",
                action="优化Dockerfile，使用多阶段构建",
                command=None
            ))
        
        return suggestions, waste
    
    def _analyze_containers(self) -> Tuple[List[OptimizationSuggestion], List[ResourceWaste]]:
        """分析容器优化空间"""
        suggestions = []
        waste = []
        
        try:
            containers = self.client.list_containers(all_containers=True)
        except Exception:
            return suggestions, waste
        
        stopped_containers = []
        unhealthy_containers = []
        resource_hogs = []
        
        for container in containers:
            if not container.is_running:
                stopped_containers.append(container)
                waste.append(ResourceWaste(
                    type="container",
                    name=container.name,
                    size=container.size if container.size else "Unknown",
                    reason="已停止的容器"
                ))
            else:
                # 检查资源使用
                if container.cpu_usage > 80:
                    resource_hogs.append((container, "CPU"))
                if container.mem_percent > 80:
                    resource_hogs.append((container, "Memory"))
        
        # 生成建议
        if stopped_containers:
            suggestions.append(OptimizationSuggestion(
                category="container",
                severity="medium",
                title=f"发现 {len(stopped_containers)} 个已停止容器",
                description="已停止的容器仍占用磁盘空间，如不再需要建议删除",
                potential_savings=f"{len(stopped_containers)} 个容器",
                action="清理已停止容器",
                command="docker container prune -f"
            ))
        
        # 资源占用过高
        if resource_hogs:
            unique_hogs = list(set([c[0].name for c in resource_hogs]))
            suggestions.append(OptimizationSuggestion(
                category="container",
                severity="medium",
                title=f"发现 {len(unique_hogs)} 个资源占用过高的容器",
                description="这些容器可能消耗过多宿主机资源，建议检查并设置限制",
                potential_savings="提升系统稳定性",
                action="设置资源限制或优化应用",
                command=None
            ))
        
        return suggestions, waste
    
    def _analyze_volumes(self) -> Tuple[List[OptimizationSuggestion], List[ResourceWaste]]:
        """分析卷优化空间"""
        suggestions = []
        waste = []
        
        try:
            volumes = self.client.list_volumes()
        except Exception:
            return suggestions, waste
        
        if volumes:
            # 检查未使用的卷（这里简化处理，实际需要更复杂的逻辑）
            suggestions.append(OptimizationSuggestion(
                category="volume",
                severity="low",
                title=f"系统中有 {len(volumes)} 个数据卷",
                description="建议定期清理不再使用的数据卷",
                potential_savings="视卷大小而定",
                action="检查并清理无用卷",
                command="docker volume prune -f"
            ))
        
        return suggestions, waste
    
    def _analyze_networks(self) -> Tuple[List[OptimizationSuggestion], List[ResourceWaste]]:
        """分析网络优化空间"""
        suggestions = []
        waste = []
        
        try:
            networks = self.client.list_networks()
        except Exception:
            return suggestions, waste
        
        # 排除默认网络
        default_networks = ["bridge", "host", "none"]
        custom_networks = [n for n in networks if n.name not in default_networks]
        
        if len(custom_networks) > 10:
            suggestions.append(OptimizationSuggestion(
                category="network",
                severity="low",
                title=f"发现 {len(custom_networks)} 个自定义网络",
                description="过多的自定义网络可能导致管理混乱",
                potential_savings="提升管理效率",
                action="清理不再使用的自定义网络",
                command="docker network prune -f"
            ))
        
        return suggestions, waste
    
    def _analyze_system(self) -> List[OptimizationSuggestion]:
        """系统级优化建议"""
        suggestions = []
        
        # 获取磁盘使用情况
        try:
            usage = self.client.get_disk_usage()
            total_size = 0
            for key, size in usage.items():
                total_size += self._parse_size(size)
            
            if total_size > 10 * 1024 * 1024 * 1024:  # > 10GB
                suggestions.append(OptimizationSuggestion(
                    category="system",
                    severity="high",
                    title="Docker磁盘使用超过10GB",
                    description="建议进行全面清理以释放磁盘空间",
                    potential_savings=self._format_size(total_size),
                    action="执行系统级清理",
                    command="docker system prune -f -a"
                ))
        except Exception:
            pass
        
        # 建议定期清理
        suggestions.append(OptimizationSuggestion(
            category="system",
            severity="low",
            title="建议设置定期清理任务",
            description="可以设置cron任务定期清理未使用的Docker资源",
            potential_savings="持续节省磁盘空间",
            action="添加定时任务",
            command="crontab -e  # 添加: 0 2 * * 0 docker system prune -f"
        ))
        
        return suggestions
    
    def _parse_size(self, size_str: str) -> int:
        """解析大小字符串为字节数"""
        if not size_str or size_str == "Unknown":
            return 0
        
        size_str = size_str.strip().upper()
        multipliers = {
            'B': 1,
            'KB': 1024,
            'MB': 1024 ** 2,
            'GB': 1024 ** 3,
            'TB': 1024 ** 4
        }
        
        for suffix, multiplier in multipliers.items():
            if size_str.endswith(suffix):
                try:
                    value = float(size_str[:-len(suffix)].strip())
                    return int(value * multiplier)
                except ValueError:
                    return 0
        
        try:
            return int(float(size_str))
        except ValueError:
            return 0
    
    def _format_size(self, size_bytes: int) -> str:
        """格式化字节数为可读字符串"""
        if size_bytes == 0:
            return "0B"
        
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f}{unit}"
            size_bytes /= 1024
        
        return f"{size_bytes:.1f}PB"
    
    def _calculate_savings(self, waste_items: List[ResourceWaste]) -> str:
        """计算潜在节省空间"""
        total = 0
        for item in waste_items:
            total += self._parse_size(item.size)
        return self._format_size(total)
    
    def _calculate_optimization_score(self, suggestions: List[OptimizationSuggestion],
                                     waste_items: List[ResourceWaste]) -> int:
        """计算优化评分（0-100，越高表示越需要优化）"""
        if not suggestions and not waste_items:
            return 0  # 完全不需要优化
        
        score = 0
        
        # 根据浪费项数量
        score += min(len(waste_items) * 5, 30)
        
        # 根据建议严重程度
        for s in suggestions:
            if s.severity == "high":
                score += 15
            elif s.severity == "medium":
                score += 8
            else:
                score += 3
        
        return min(score, 100)
    
    def quick_cleanup(self, dry_run: bool = True) -> Dict[str, Any]:
        """快速清理建议"""
        results = {
            "dry_run": dry_run,
            "actions": [],
            "total_savings": "0B"
        }
        
        analysis = self.analyze()
        
        # 按类别分组建议
        by_category = {}
        for s in analysis["suggestions"]:
            if s.category not in by_category:
                by_category[s.category] = []
            by_category[s.category].append(s)
        
        # 生成清理命令
        commands = []
        if "image" in by_category:
            commands.append(("清理悬空镜像", "docker image prune -f"))
        if "container" in by_category:
            commands.append(("清理已停止容器", "docker container prune -f"))
        if "volume" in by_category:
            commands.append(("清理未使用卷", "docker volume prune -f"))
        if "network" in by_category:
            commands.append(("清理未使用网络", "docker network prune -f"))
        
        # 如果有多项需要清理，建议系统级清理
        if len(commands) >= 3:
            commands.append(("系统级全面清理", "docker system prune -f -a --volumes"))
        
        results["actions"] = commands
        results["total_savings"] = analysis["estimated_savings"]
        results["optimization_score"] = analysis["optimization_score"]
        
        return results
