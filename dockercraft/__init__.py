"""
DockerCraft - Lightweight Terminal Docker Intelligent Management Engine
轻量级终端Docker智能管理引擎

A zero-dependency, pure Python TUI tool for Docker container management
with intelligent health diagnostics and resource optimization.
"""

__version__ = "1.0.0"
__author__ = "DockerCraft Team"
__license__ = "MIT"

from .core import DockerCraft
from .docker_client import DockerClient
from .ui import TUI
from .health import HealthChecker
from .optimizer import ResourceOptimizer

__all__ = [
    "DockerCraft",
    "DockerClient", 
    "TUI",
    "HealthChecker",
    "ResourceOptimizer",
]
