"""
Docker Client Module - Pure Python Docker API client using subprocess
零依赖Docker客户端模块 - 使用subprocess调用docker命令
"""

import subprocess
import json
import re
from typing import List, Dict, Optional, Any, Tuple
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Container:
    """容器数据类"""
    id: str
    name: str
    image: str
    status: str
    state: str  # running, exited, paused, etc.
    ports: str
    created: str
    size: str
    cpu_usage: float = 0.0
    mem_usage: str = "0B"
    mem_percent: float = 0.0
    
    @property
    def is_running(self) -> bool:
        return self.state == "running"
    
    @property
    def short_id(self) -> str:
        return self.id[:12]


@dataclass
class Image:
    """镜像数据类"""
    id: str
    repository: str
    tag: str
    created: str
    size: str
    
    @property
    def short_id(self) -> str:
        return self.id[7:19] if self.id.startswith("sha256:") else self.id[:12]


@dataclass
class Volume:
    """卷数据类"""
    name: str
    driver: str
    mountpoint: str
    created: str
    size: str = "Unknown"
    
    @property
    def short_name(self) -> str:
        return self.name[:20] + "..." if len(self.name) > 20 else self.name


@dataclass
class Network:
    """网络数据类"""
    id: str
    name: str
    driver: str
    scope: str
    created: str
    
    @property
    def short_id(self) -> str:
        return self.id[:12]


class DockerClient:
    """Docker客户端 - 通过subprocess调用docker命令"""
    
    def __init__(self):
        self._check_docker()
    
    def _check_docker(self) -> bool:
        """检查Docker是否安装并可运行"""
        try:
            result = subprocess.run(
                ["docker", "--version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            return result.returncode == 0
        except (subprocess.TimeoutExpired, FileNotFoundError):
            raise DockerError("Docker is not installed or not in PATH")
    
    def _run(self, cmd: List[str], capture_json: bool = False) -> Tuple[int, str, str]:
        """执行docker命令"""
        try:
            result = subprocess.run(
                ["docker"] + cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            return result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired:
            raise DockerError(f"Command timed out: docker {' '.join(cmd)}")
        except FileNotFoundError:
            raise DockerError("Docker command not found")
    
    # ==================== 容器操作 ====================
    
    def list_containers(self, all_containers: bool = True) -> List[Container]:
        """获取容器列表"""
        cmd = ["ps", "-a"] if all_containers else ["ps"]
        cmd.extend(["--format", "{{.ID}}|{{.Names}}|{{.Image}}|{{.Status}}|{{.Ports}}|{{.CreatedAt}}|{{.Size}}"])
        
        returncode, stdout, stderr = self._run(cmd)
        
        if returncode != 0:
            raise DockerError(f"Failed to list containers: {stderr}")
        
        containers = []
        for line in stdout.strip().split("\n"):
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 6:
                status = parts[3]
                state = "running" if "Up" in status else "exited" if "Exited" in status else "unknown"
                
                container = Container(
                    id=parts[0],
                    name=parts[1],
                    image=parts[2],
                    status=status,
                    state=state,
                    ports=parts[4] if len(parts) > 4 else "",
                    created=parts[5] if len(parts) > 5 else "",
                    size=parts[6] if len(parts) > 6 else ""
                )
                containers.append(container)
        
        # 获取资源使用统计
        self._enrich_container_stats(containers)
        return containers
    
    def _enrich_container_stats(self, containers: List[Container]) -> None:
        """为容器添加资源使用统计"""
        running = [c for c in containers if c.is_running]
        if not running:
            return
        
        try:
            # 使用docker stats获取资源使用
            cmd = ["stats", "--no-stream", "--format", 
                   "{{.Container}}|{{.CPUPerc}}|{{.MemUsage}}|{{.MemPerc}}"]
            returncode, stdout, _ = self._run(cmd)
            
            if returncode == 0:
                for line in stdout.strip().split("\n"):
                    if not line:
                        continue
                    parts = line.split("|")
                    if len(parts) >= 4:
                        cid = parts[0]
                        for c in containers:
                            if c.id.startswith(cid):
                                # 解析CPU百分比
                                try:
                                    c.cpu_usage = float(parts[1].replace("%", ""))
                                except ValueError:
                                    c.cpu_usage = 0.0
                                # 解析内存
                                c.mem_usage = parts[2]
                                # 解析内存百分比
                                try:
                                    c.mem_percent = float(parts[3].replace("%", ""))
                                except ValueError:
                                    c.mem_percent = 0.0
                                break
        except Exception:
            pass  # 统计失败不影响主功能
    
    def start_container(self, container_id: str) -> bool:
        """启动容器"""
        returncode, _, stderr = self._run(["start", container_id])
        if returncode != 0:
            raise DockerError(f"Failed to start container: {stderr}")
        return True
    
    def stop_container(self, container_id: str, timeout: int = 10) -> bool:
        """停止容器"""
        returncode, _, stderr = self._run(["stop", "-t", str(timeout), container_id])
        if returncode != 0:
            raise DockerError(f"Failed to stop container: {stderr}")
        return True
    
    def restart_container(self, container_id: str, timeout: int = 10) -> bool:
        """重启容器"""
        returncode, _, stderr = self._run(["restart", "-t", str(timeout), container_id])
        if returncode != 0:
            raise DockerError(f"Failed to restart container: {stderr}")
        return True
    
    def remove_container(self, container_id: str, force: bool = False) -> bool:
        """删除容器"""
        cmd = ["rm"]
        if force:
            cmd.append("-f")
        cmd.append(container_id)
        
        returncode, _, stderr = self._run(cmd)
        if returncode != 0:
            raise DockerError(f"Failed to remove container: {stderr}")
        return True
    
    def get_container_logs(self, container_id: str, tail: int = 100, 
                          follow: bool = False) -> str:
        """获取容器日志"""
        cmd = ["logs", "--tail", str(tail)]
        if follow:
            cmd.append("-f")
        cmd.append(container_id)
        
        returncode, stdout, stderr = self._run(cmd)
        if returncode != 0:
            raise DockerError(f"Failed to get logs: {stderr}")
        return stdout + stderr
    
    def inspect_container(self, container_id: str) -> Dict[str, Any]:
        """获取容器详细信息"""
        returncode, stdout, stderr = self._run(
            ["inspect", "--format", "json", container_id]
        )
        if returncode != 0:
            raise DockerError(f"Failed to inspect container: {stderr}")
        
        try:
            return json.loads(stdout)[0] if stdout.strip() else {}
        except json.JSONDecodeError:
            return {}
    
    def exec_in_container(self, container_id: str, command: str) -> Tuple[str, str]:
        """在容器中执行命令"""
        returncode, stdout, stderr = self._run(
            ["exec", container_id, "sh", "-c", command]
        )
        return stdout, stderr
    
    def run_container(self, image: str, name: Optional[str] = None,
                     ports: Optional[List[str]] = None,
                     volumes: Optional[List[str]] = None,
                     env: Optional[List[str]] = None,
                     detach: bool = True) -> str:
        """运行新容器"""
        cmd = ["run"]
        if detach:
            cmd.append("-d")
        if name:
            cmd.extend(["--name", name])
        if ports:
            for port in ports:
                cmd.extend(["-p", port])
        if volumes:
            for vol in volumes:
                cmd.extend(["-v", vol])
        if env:
            for e in env:
                cmd.extend(["-e", e])
        cmd.append(image)
        
        returncode, stdout, stderr = self._run(cmd)
        if returncode != 0:
            raise DockerError(f"Failed to run container: {stderr}")
        return stdout.strip()
    
    # ==================== 镜像操作 ====================
    
    def list_images(self) -> List[Image]:
        """获取镜像列表"""
        cmd = ["images", "--format", 
               "{{.ID}}|{{.Repository}}|{{.Tag}}|{{.CreatedAt}}|{{.Size}}"]
        
        returncode, stdout, stderr = self._run(cmd)
        
        if returncode != 0:
            raise DockerError(f"Failed to list images: {stderr}")
        
        images = []
        for line in stdout.strip().split("\n"):
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 5:
                images.append(Image(
                    id=parts[0],
                    repository=parts[1],
                    tag=parts[2],
                    created=parts[3],
                    size=parts[4]
                ))
        return images
    
    def pull_image(self, image: str) -> bool:
        """拉取镜像"""
        returncode, _, stderr = self._run(["pull", image])
        if returncode != 0:
            raise DockerError(f"Failed to pull image: {stderr}")
        return True
    
    def remove_image(self, image_id: str, force: bool = False) -> bool:
        """删除镜像"""
        cmd = ["rmi"]
        if force:
            cmd.append("-f")
        cmd.append(image_id)
        
        returncode, _, stderr = self._run(cmd)
        if returncode != 0:
            raise DockerError(f"Failed to remove image: {stderr}")
        return True
    
    def prune_images(self) -> Tuple[int, str]:
        """清理未使用的镜像"""
        returncode, stdout, stderr = self._run(["image", "prune", "-f"])
        if returncode != 0:
            raise DockerError(f"Failed to prune images: {stderr}")
        
        # 解析释放的空间
        match = re.search(r'reclaimed ([\d.]+\s*[KMGT]?B)', stdout + stderr)
        reclaimed = match.group(1) if match else "Unknown"
        
        return returncode, reclaimed
    
    def build_image(self, path: str, tag: Optional[str] = None) -> bool:
        """构建镜像"""
        cmd = ["build"]
        if tag:
            cmd.extend(["-t", tag])
        cmd.append(path)
        
        returncode, _, stderr = self._run(cmd)
        if returncode != 0:
            raise DockerError(f"Failed to build image: {stderr}")
        return True
    
    # ==================== 卷操作 ====================
    
    def list_volumes(self) -> List[Volume]:
        """获取卷列表"""
        cmd = ["volume", "ls", "--format", 
               "{{.Name}}|{{.Driver}}|{{.Mountpoint}}|{{.CreatedAt}}"]
        
        returncode, stdout, stderr = self._run(cmd)
        
        if returncode != 0:
            raise DockerError(f"Failed to list volumes: {stderr}")
        
        volumes = []
        for line in stdout.strip().split("\n"):
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 4:
                volumes.append(Volume(
                    name=parts[0],
                    driver=parts[1],
                    mountpoint=parts[2],
                    created=parts[3]
                ))
        return volumes
    
    def remove_volume(self, name: str, force: bool = False) -> bool:
        """删除卷"""
        cmd = ["volume", "rm"]
        if force:
            cmd.append("-f")
        cmd.append(name)
        
        returncode, _, stderr = self._run(cmd)
        if returncode != 0:
            raise DockerError(f"Failed to remove volume: {stderr}")
        return True
    
    def prune_volumes(self) -> Tuple[int, str]:
        """清理未使用的卷"""
        returncode, stdout, stderr = self._run(["volume", "prune", "-f"])
        if returncode != 0:
            raise DockerError(f"Failed to prune volumes: {stderr}")
        
        match = re.search(r'reclaimed ([\d.]+\s*[KMGT]?B)', stdout + stderr)
        reclaimed = match.group(1) if match else "Unknown"
        
        return returncode, reclaimed
    
    # ==================== 网络操作 ====================
    
    def list_networks(self) -> List[Network]:
        """获取网络列表"""
        cmd = ["network", "ls", "--format",
               "{{.ID}}|{{.Name}}|{{.Driver}}|{{.Scope}}|{{.CreatedAt}}"]
        
        returncode, stdout, stderr = self._run(cmd)
        
        if returncode != 0:
            raise DockerError(f"Failed to list networks: {stderr}")
        
        networks = []
        for line in stdout.strip().split("\n"):
            if not line:
                continue
            parts = line.split("|")
            if len(parts) >= 5:
                networks.append(Network(
                    id=parts[0],
                    name=parts[1],
                    driver=parts[2],
                    scope=parts[3],
                    created=parts[4]
                ))
        return networks
    
    def remove_network(self, network_id: str) -> bool:
        """删除网络"""
        returncode, _, stderr = self._run(["network", "rm", network_id])
        if returncode != 0:
            raise DockerError(f"Failed to remove network: {stderr}")
        return True
    
    def prune_networks(self) -> Tuple[int, str]:
        """清理未使用的网络"""
        returncode, stdout, stderr = self._run(["network", "prune", "-f"])
        if returncode != 0:
            raise DockerError(f"Failed to prune networks: {stderr}")
        return returncode, ""
    
    # ==================== 系统信息 ====================
    
    def system_info(self) -> Dict[str, Any]:
        """获取Docker系统信息"""
        returncode, stdout, stderr = self._run(["system", "df", "-v"])
        if returncode != 0:
            raise DockerError(f"Failed to get system info: {stderr}")
        
        info = {
            "images": {"count": 0, "size": "0B"},
            "containers": {"count": 0, "size": "0B"},
            "volumes": {"count": 0, "size": "0B"},
            "build_cache": {"count": 0, "size": "0B"}
        }
        
        current_section = None
        for line in stdout.strip().split("\n"):
            if line.startswith("Images"):
                current_section = "images"
            elif line.startswith("Containers"):
                current_section = "containers"
            elif line.startswith("Local Volumes"):
                current_section = "volumes"
            elif line.startswith("Build Cache"):
                current_section = "build_cache"
            elif current_section and line.strip():
                parts = line.split()
                if len(parts) >= 2:
                    try:
                        info[current_section]["count"] = int(parts[0])
                        info[current_section]["size"] = parts[1]
                    except (ValueError, IndexError):
                        pass
        
        return info
    
    def get_disk_usage(self) -> Dict[str, str]:
        """获取磁盘使用情况"""
        returncode, stdout, stderr = self._run(["system", "df"])
        if returncode != 0:
            raise DockerError(f"Failed to get disk usage: {stderr}")
        
        usage = {}
        for line in stdout.strip().split("\n"):
            if "Images" in line:
                usage["images"] = line.split()[-1] if line.split() else "0B"
            elif "Containers" in line:
                usage["containers"] = line.split()[-1] if line.split() else "0B"
            elif "Local Volumes" in line:
                usage["volumes"] = line.split()[-1] if line.split() else "0B"
            elif "Build Cache" in line:
                usage["build_cache"] = line.split()[-1] if line.split() else "0B"
        
        return usage
    
    def prune_system(self) -> Tuple[int, str]:
        """清理整个系统"""
        returncode, stdout, stderr = self._run(["system", "prune", "-f", "-a"])
        if returncode != 0:
            raise DockerError(f"Failed to prune system: {stderr}")
        
        match = re.search(r'reclaimed ([\d.]+\s*[KMGT]?B)', stdout + stderr)
        reclaimed = match.group(1) if match else "Unknown"
        
        return returncode, reclaimed


class DockerError(Exception):
    """Docker操作错误"""
    pass
