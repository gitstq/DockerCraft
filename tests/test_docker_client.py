"""
Tests for Docker Client module
"""

import unittest
from unittest.mock import patch, MagicMock
from dockercraft.docker_client import DockerClient, Container, Image, DockerError


class TestDockerClient(unittest.TestCase):
    """测试DockerClient类"""
    
    @patch('dockercraft.docker_client.subprocess.run')
    def test_check_docker_installed(self, mock_run):
        """测试Docker安装检查"""
        mock_run.return_value = MagicMock(returncode=0)
        client = DockerClient()
        self.assertTrue(client._check_docker())
    
    @patch('dockercraft.docker_client.subprocess.run')
    def test_list_containers(self, mock_run):
        """测试列出容器"""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="abc123|test|nginx|Up 2 hours|80:80|2024-01-01|10MB\n"
        )
        client = DockerClient()
        containers = client.list_containers()
        self.assertEqual(len(containers), 1)
        self.assertEqual(containers[0].name, "test")
        self.assertTrue(containers[0].is_running)
    
    @patch('dockercraft.docker_client.subprocess.run')
    def test_list_images(self, mock_run):
        """测试列出镜像"""
        mock_run.return_value = MagicMock(
            returncode=0,
            stdout="sha256:abc123|nginx|latest|2024-01-01|150MB\n"
        )
        client = DockerClient()
        images = client.list_images()
        self.assertEqual(len(images), 1)
        self.assertEqual(images[0].repository, "nginx")
        self.assertEqual(images[0].tag, "latest")


class TestContainerDataclass(unittest.TestCase):
    """测试Container数据类"""
    
    def test_container_properties(self):
        """测试容器属性"""
        container = Container(
            id="abc123def456",
            name="test-container",
            image="nginx:latest",
            status="Up 2 hours",
            state="running",
            ports="80:80",
            created="2024-01-01",
            size="10MB"
        )
        self.assertTrue(container.is_running)
        self.assertEqual(container.short_id, "abc123def456")


if __name__ == '__main__':
    unittest.main()
