"""
Core Module - Main application logic and CLI interface
核心模块 - 主应用逻辑和CLI接口
"""

import argparse
import sys
import os
from typing import Optional, List

from .docker_client import DockerClient, DockerError
from .health import HealthChecker
from .optimizer import ResourceOptimizer
from .ui import TUI


class DockerCraft:
    """DockerCraft主类"""
    
    def __init__(self):
        self.client = DockerClient()
        self.health = HealthChecker(self.client)
        self.optimizer = ResourceOptimizer(self.client)
        self.tui = TUI(self.client, self.health, self.optimizer)
    
    def run(self, args: Optional[List[str]] = None) -> int:
        """运行应用"""
        parser = self._create_parser()
        parsed_args = parser.parse_args(args)
        
        if parsed_args.command is None:
            # 无命令时启动TUI
            return self._run_tui()
        
        # 执行子命令
        command_map = {
            "ps": self._cmd_ps,
            "images": self._cmd_images,
            "start": self._cmd_start,
            "stop": self._cmd_stop,
            "restart": self._cmd_restart,
            "rm": self._cmd_rm,
            "rmi": self._cmd_rmi,
            "logs": self._cmd_logs,
            "health": self._cmd_health,
            "optimize": self._cmd_optimize,
            "prune": self._cmd_prune,
            "stats": self._cmd_stats,
            "exec": self._cmd_exec,
            "run": self._cmd_run,
            "pull": self._cmd_pull,
            "volumes": self._cmd_volumes,
            "networks": self._cmd_networks,
        }
        
        handler = command_map.get(parsed_args.command)
        if handler:
            return handler(parsed_args)
        else:
            parser.print_help()
            return 1
    
    def _create_parser(self) -> argparse.ArgumentParser:
        """创建参数解析器"""
        parser = argparse.ArgumentParser(
            prog="dockercraft",
            description="🐳 DockerCraft - Lightweight Terminal Docker Intelligent Management Engine",
            formatter_class=argparse.RawDescriptionHelpFormatter,
            epilog="""
Examples:
  dockercraft                    Launch interactive TUI
  dockercraft ps                 List all containers
  dockercraft ps -a              List all containers (including stopped)
  dockercraft start web          Start container named 'web'
  dockercraft stop web           Stop container named 'web'
  dockercraft logs web           View logs of container 'web'
  dockercraft health             Run health check on all containers
  dockercraft optimize           Analyze and optimize Docker resources
  dockercraft prune              Clean up unused Docker resources
            """
        )
        
        parser.add_argument(
            "-v", "--version",
            action="version",
            version="%(prog)s 1.0.0"
        )
        
        subparsers = parser.add_subparsers(dest="command", help="Available commands")
        
        # ps command
        ps_parser = subparsers.add_parser("ps", help="List containers")
        ps_parser.add_argument("-a", "--all", action="store_true", help="Show all containers")
        ps_parser.add_argument("-q", "--quiet", action="store_true", help="Only display IDs")
        
        # images command
        images_parser = subparsers.add_parser("images", help="List images")
        images_parser.add_argument("-q", "--quiet", action="store_true", help="Only display IDs")
        
        # start command
        start_parser = subparsers.add_parser("start", help="Start container(s)")
        start_parser.add_argument("containers", nargs="+", help="Container name(s) or ID(s)")
        
        # stop command
        stop_parser = subparsers.add_parser("stop", help="Stop container(s)")
        stop_parser.add_argument("containers", nargs="+", help="Container name(s) or ID(s)")
        stop_parser.add_argument("-t", "--time", type=int, default=10, help="Seconds to wait before killing")
        
        # restart command
        restart_parser = subparsers.add_parser("restart", help="Restart container(s)")
        restart_parser.add_argument("containers", nargs="+", help="Container name(s) or ID(s)")
        restart_parser.add_argument("-t", "--time", type=int, default=10, help="Seconds to wait before killing")
        
        # rm command
        rm_parser = subparsers.add_parser("rm", help="Remove container(s)")
        rm_parser.add_argument("containers", nargs="+", help="Container name(s) or ID(s)")
        rm_parser.add_argument("-f", "--force", action="store_true", help="Force removal")
        
        # rmi command
        rmi_parser = subparsers.add_parser("rmi", help="Remove image(s)")
        rmi_parser.add_argument("images", nargs="+", help="Image name(s) or ID(s)")
        rmi_parser.add_argument("-f", "--force", action="store_true", help="Force removal")
        
        # logs command
        logs_parser = subparsers.add_parser("logs", help="View container logs")
        logs_parser.add_argument("container", help="Container name or ID")
        logs_parser.add_argument("-f", "--follow", action="store_true", help="Follow log output")
        logs_parser.add_argument("-n", "--tail", type=int, default=100, help="Number of lines to show")
        
        # health command
        health_parser = subparsers.add_parser("health", help="Run health check")
        health_parser.add_argument("container", nargs="?", help="Specific container (default: all)")
        health_parser.add_argument("-j", "--json", action="store_true", help="Output in JSON format")
        
        # optimize command
        optimize_parser = subparsers.add_parser("optimize", help="Analyze and optimize resources")
        optimize_parser.add_argument("--cleanup", action="store_true", help="Perform cleanup")
        optimize_parser.add_argument("-j", "--json", action="store_true", help="Output in JSON format")
        
        # prune command
        prune_parser = subparsers.add_parser("prune", help="Clean up unused resources")
        prune_parser.add_argument("--images", action="store_true", help="Clean unused images")
        prune_parser.add_argument("--containers", action="store_true", help="Clean stopped containers")
        prune_parser.add_argument("--volumes", action="store_true", help="Clean unused volumes")
        prune_parser.add_argument("--all", action="store_true", help="Clean everything")
        
        # stats command
        stats_parser = subparsers.add_parser("stats", help="Show resource usage statistics")
        stats_parser.add_argument("container", nargs="?", help="Specific container (default: all)")
        
        # exec command
        exec_parser = subparsers.add_parser("exec", help="Execute command in container")
        exec_parser.add_argument("container", help="Container name or ID")
        exec_parser.add_argument("command", help="Command to execute")
        
        # run command
        run_parser = subparsers.add_parser("run", help="Run a new container")
        run_parser.add_argument("image", help="Image to run")
        run_parser.add_argument("--name", help="Container name")
        run_parser.add_argument("-p", "--port", action="append", help="Port mapping (host:container)")
        run_parser.add_argument("-v", "--volume", action="append", help="Volume mount (host:container)")
        run_parser.add_argument("-e", "--env", action="append", help="Environment variable")
        run_parser.add_argument("-d", "--detach", action="store_true", default=True, help="Run in background")
        
        # pull command
        pull_parser = subparsers.add_parser("pull", help="Pull an image")
        pull_parser.add_argument("image", help="Image name")
        
        # volumes command
        volumes_parser = subparsers.add_parser("volumes", help="List volumes")
        
        # networks command
        networks_parser = subparsers.add_parser("networks", help="List networks")
        
        return parser
    
    def _run_tui(self) -> int:
        """运行TUI界面"""
        try:
            return curses.wrapper(self.tui.run)
        except Exception as e:
            print(f"Error starting TUI: {e}", file=sys.stderr)
            return 1
    
    def _cmd_ps(self, args) -> int:
        """列出容器"""
        try:
            containers = self.client.list_containers(all_containers=args.all)
            
            if args.quiet:
                for c in containers:
                    print(c.short_id)
            else:
                print(f"{'CONTAINER ID':<15}{'NAME':<25}{'IMAGE':<25}{'STATUS':<20}{'PORTS'}")
                print("-" * 120)
                for c in containers:
                    ports = c.ports if c.ports else "-"
                    print(f"{c.short_id:<15}{c.name[:24]:<25}{c.image[:24]:<25}{c.status[:19]:<20}{ports[:30]}")
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_images(self, args) -> int:
        """列出镜像"""
        try:
            images = self.client.list_images()
            
            if args.quiet:
                for img in images:
                    print(img.short_id)
            else:
                print(f"{'REPOSITORY':<35}{'TAG':<15}{'IMAGE ID':<15}{'CREATED':<25}{'SIZE'}")
                print("-" * 110)
                for img in images:
                    print(f"{img.repository[:34]:<35}{img.tag[:14]:<15}{img.short_id:<15}{img.created[:24]:<25}{img.size}")
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_start(self, args) -> int:
        """启动容器"""
        for name in args.containers:
            try:
                self.client.start_container(name)
                print(f"Started: {name}")
            except DockerError as e:
                print(f"Error starting {name}: {e}", file=sys.stderr)
        return 0
    
    def _cmd_stop(self, args) -> int:
        """停止容器"""
        for name in args.containers:
            try:
                self.client.stop_container(name, timeout=args.time)
                print(f"Stopped: {name}")
            except DockerError as e:
                print(f"Error stopping {name}: {e}", file=sys.stderr)
        return 0
    
    def _cmd_restart(self, args) -> int:
        """重启容器"""
        for name in args.containers:
            try:
                self.client.restart_container(name, timeout=args.time)
                print(f"Restarted: {name}")
            except DockerError as e:
                print(f"Error restarting {name}: {e}", file=sys.stderr)
        return 0
    
    def _cmd_rm(self, args) -> int:
        """删除容器"""
        for name in args.containers:
            try:
                self.client.remove_container(name, force=args.force)
                print(f"Removed: {name}")
            except DockerError as e:
                print(f"Error removing {name}: {e}", file=sys.stderr)
        return 0
    
    def _cmd_rmi(self, args) -> int:
        """删除镜像"""
        for name in args.images:
            try:
                self.client.remove_image(name, force=args.force)
                print(f"Removed: {name}")
            except DockerError as e:
                print(f"Error removing {name}: {e}", file=sys.stderr)
        return 0
    
    def _cmd_logs(self, args) -> int:
        """查看日志"""
        try:
            logs = self.client.get_container_logs(
                args.container,
                tail=args.tail,
                follow=args.follow
            )
            print(logs)
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_health(self, args) -> int:
        """健康检查"""
        import json as json_module
        
        try:
            if args.container:
                score = self.health.check_container(args.container)
                scores = [score]
            else:
                scores = self.health.batch_check()
            
            if args.json:
                output = []
                for s in scores:
                    output.append({
                        "container_id": s.container_id,
                        "container_name": s.container_name,
                        "score": s.overall_score,
                        "status": s.status,
                        "recommendations": s.recommendations
                    })
                print(json_module.dumps(output, indent=2))
            else:
                print(f"{'CONTAINER':<30}{'SCORE':<10}{'STATUS':<12}{'RECOMMENDATIONS'}")
                print("-" * 100)
                for s in scores:
                    status_icon = "✓" if s.status == "healthy" else "⚠" if s.status == "warning" else "✗"
                    rec = s.recommendations[0] if s.recommendations else "None"
                    print(f"{s.container_name[:29]:<30}{s.overall_score:<10}{status_icon} {s.status:<10}{rec[:40]}")
                
                # 打印系统摘要
                summary = self.health.get_system_health_summary()
                print("\n" + "=" * 50)
                print(f"System Health Summary:")
                print(f"  Total: {summary['total_containers']} | Healthy: {summary['healthy']} | Warning: {summary['warning']} | Critical: {summary['critical']}")
                print(f"  Average Score: {summary['average_score']}/100")
            return 0
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_optimize(self, args) -> int:
        """资源优化"""
        import json as json_module
        
        try:
            analysis = self.optimizer.analyze()
            
            if args.json:
                output = {
                    "total_waste_items": analysis["total_waste_items"],
                    "estimated_savings": analysis["estimated_savings"],
                    "optimization_score": analysis["optimization_score"],
                    "suggestions": [
                        {
                            "category": s.category,
                            "severity": s.severity,
                            "title": s.title,
                            "description": s.description,
                            "potential_savings": s.potential_savings,
                            "action": s.action,
                            "command": s.command
                        }
                        for s in analysis["suggestions"]
                    ]
                }
                print(json_module.dumps(output, indent=2))
            else:
                print("=" * 60)
                print("🐳 DockerCraft Resource Optimization Report")
                print("=" * 60)
                print(f"\n📊 Summary:")
                print(f"   Waste Items: {analysis['total_waste_items']}")
                print(f"   Estimated Savings: {analysis['estimated_savings']}")
                print(f"   Optimization Score: {analysis['optimization_score']}/100")
                
                if analysis["suggestions"]:
                    print(f"\n💡 Top Suggestions:")
                    for i, s in enumerate(analysis["suggestions"][:10], 1):
                        icon = "🔴" if s.severity == "high" else "🟡" if s.severity == "medium" else "🟢"
                        print(f"\n   {i}. {icon} [{s.severity.upper()}] {s.title}")
                        print(f"      {s.description}")
                        print(f"      Potential Savings: {s.potential_savings}")
                        if s.command:
                            print(f"      Command: {s.command}")
                
                if args.cleanup:
                    print("\n🧹 Performing cleanup...")
                    cleanup = self.optimizer.quick_cleanup(dry_run=False)
                    print(f"   Cleanup actions: {len(cleanup['actions'])}")
            return 0
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_prune(self, args) -> int:
        """清理资源"""
        try:
            if args.all or (not args.images and not args.containers and not args.volumes):
                code, savings = self.client.prune_system()
                print(f"System cleanup complete. Reclaimed: {savings}")
            else:
                if args.images:
                    code, savings = self.client.prune_images()
                    print(f"Images cleaned. Reclaimed: {savings}")
                if args.containers:
                    # Docker doesn't have direct container prune via our client
                    print("Container cleanup: Use 'dockercraft rm' to remove specific containers")
                if args.volumes:
                    code, savings = self.client.prune_volumes()
                    print(f"Volumes cleaned. Reclaimed: {savings}")
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_stats(self, args) -> int:
        """显示统计信息"""
        try:
            info = self.client.system_info()
            usage = self.client.get_disk_usage()
            
            print("=" * 50)
            print("🐳 Docker System Statistics")
            print("=" * 50)
            print(f"\n📦 Images:")
            print(f"   Count: {info['images']['count']}")
            print(f"   Size: {usage.get('images', '0B')}")
            
            print(f"\n🐳 Containers:")
            print(f"   Count: {info['containers']['count']}")
            print(f"   Size: {usage.get('containers', '0B')}")
            
            print(f"\n💾 Volumes:")
            print(f"   Count: {info['volumes']['count']}")
            print(f"   Size: {usage.get('volumes', '0B')}")
            
            print(f"\n🔧 Build Cache:")
            print(f"   Size: {usage.get('build_cache', '0B')}")
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_exec(self, args) -> int:
        """在容器中执行命令"""
        try:
            stdout, stderr = self.client.exec_in_container(args.container, args.command)
            if stdout:
                print(stdout)
            if stderr:
                print(stderr, file=sys.stderr)
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_run(self, args) -> int:
        """运行新容器"""
        try:
            container_id = self.client.run_container(
                image=args.image,
                name=args.name,
                ports=args.port,
                volumes=args.volume,
                env=args.env,
                detach=args.detach
            )
            print(f"Container started: {container_id[:12]}")
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_pull(self, args) -> int:
        """拉取镜像"""
        try:
            print(f"Pulling image: {args.image}")
            self.client.pull_image(args.image)
            print(f"Successfully pulled: {args.image}")
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_volumes(self, args) -> int:
        """列出卷"""
        try:
            volumes = self.client.list_volumes()
            print(f"{'VOLUME NAME':<40}{'DRIVER':<15}{'CREATED'}")
            print("-" * 80)
            for v in volumes:
                print(f"{v.name[:39]:<40}{v.driver:<15}{v.created}")
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _cmd_networks(self, args) -> int:
        """列出网络"""
        try:
            networks = self.client.list_networks()
            print(f"{'NETWORK ID':<15}{'NAME':<25}{'DRIVER':<15}{'SCOPE'}")
            print("-" * 70)
            for n in networks:
                print(f"{n.short_id:<15}{n.name[:24]:<25}{n.driver:<15}{n.scope}")
            return 0
        except DockerError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1


def main():
    """主入口函数"""
    app = DockerCraft()
    return app.run()


if __name__ == "__main__":
    sys.exit(main())
