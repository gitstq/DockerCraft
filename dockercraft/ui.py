"""
TUI Module - Terminal User Interface using curses
终端用户界面模块 - 使用curses实现
"""

import curses
import os
import sys
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass


@dataclass
class Theme:
    """主题配置"""
    name: str
    bg_color: int
    fg_color: int
    header_color: int
    selected_color: int
    border_color: int
    success_color: int
    warning_color: int
    error_color: int
    info_color: int


# 预定义主题
THEMES = {
    "default": Theme(
        name="Default",
        bg_color=curses.COLOR_BLACK,
        fg_color=curses.COLOR_WHITE,
        header_color=curses.COLOR_CYAN,
        selected_color=curses.COLOR_BLUE,
        border_color=curses.COLOR_WHITE,
        success_color=curses.COLOR_GREEN,
        warning_color=curses.COLOR_YELLOW,
        error_color=curses.COLOR_RED,
        info_color=curses.COLOR_MAGENTA
    ),
    "dark": Theme(
        name="Dark",
        bg_color=curses.COLOR_BLACK,
        fg_color=curses.COLOR_WHITE,
        header_color=curses.COLOR_BLUE,
        selected_color=curses.COLOR_CYAN,
        border_color=curses.COLOR_WHITE,
        success_color=curses.COLOR_GREEN,
        warning_color=curses.COLOR_YELLOW,
        error_color=curses.COLOR_RED,
        info_color=curses.COLOR_MAGENTA
    ),
    "light": Theme(
        name="Light",
        bg_color=curses.COLOR_WHITE,
        fg_color=curses.COLOR_BLACK,
        header_color=curses.COLOR_BLUE,
        selected_color=curses.COLOR_CYAN,
        border_color=curses.COLOR_BLACK,
        success_color=curses.COLOR_GREEN,
        warning_color=curses.COLOR_YELLOW,
        error_color=curses.COLOR_RED,
        info_color=curses.COLOR_MAGENTA
    ),
    "ocean": Theme(
        name="Ocean",
        bg_color=curses.COLOR_BLACK,
        fg_color=curses.COLOR_CYAN,
        header_color=curses.COLOR_BLUE,
        selected_color=curses.COLOR_GREEN,
        border_color=curses.COLOR_CYAN,
        success_color=curses.COLOR_GREEN,
        warning_color=curses.COLOR_YELLOW,
        error_color=curses.COLOR_RED,
        info_color=curses.COLOR_WHITE
    )
}


class TUI:
    """终端用户界面"""
    
    def __init__(self, docker_client, health_checker, optimizer):
        self.client = docker_client
        self.health = health_checker
        self.optimizer = optimizer
        self.theme = THEMES["default"]
        self.current_view = "containers"
        self.selected_idx = 0
        self.scroll_offset = 0
        self.message = ""
        self.message_timeout = 0
        
    def init_colors(self):
        """初始化颜色"""
        curses.start_color()
        curses.use_default_colors()
        
        # 初始化颜色对
        curses.init_pair(1, self.theme.fg_color, self.theme.bg_color)  # 默认
        curses.init_pair(2, self.theme.header_color, self.theme.bg_color)  # 标题
        curses.init_pair(3, self.theme.selected_color, self.theme.bg_color)  # 选中
        curses.init_pair(4, self.theme.border_color, self.theme.bg_color)  # 边框
        curses.init_pair(5, self.theme.success_color, self.theme.bg_color)  # 成功
        curses.init_pair(6, self.theme.warning_color, self.theme.bg_color)  # 警告
        curses.init_pair(7, self.theme.error_color, self.theme.bg_color)  # 错误
        curses.init_pair(8, self.theme.info_color, self.theme.bg_color)  # 信息
        
        # 高亮选中项
        curses.init_pair(9, curses.COLOR_WHITE, self.theme.selected_color)
    
    def run(self, stdscr):
        """主运行循环"""
        self.stdscr = stdscr
        self.init_colors()
        
        # 隐藏光标
        curses.curs_set(0)
        
        # 启用键盘输入
        stdscr.keypad(True)
        stdscr.timeout(100)  # 100ms刷新
        
        running = True
        while running:
            try:
                self.render()
                
                key = stdscr.getch()
                if key != -1:
                    running = self.handle_input(key)
                    
            except KeyboardInterrupt:
                running = False
            except curses.error:
                pass
        
        return 0
    
    def render(self):
        """渲染界面"""
        self.stdscr.clear()
        height, width = self.stdscr.getmaxyx()
        
        # 绘制标题栏
        self._draw_header(width)
        
        # 绘制主内容区
        content_height = height - 4
        if self.current_view == "containers":
            self._draw_containers(1, width, content_height)
        elif self.current_view == "images":
            self._draw_images(1, width, content_height)
        elif self.current_view == "volumes":
            self._draw_volumes(1, width, content_height)
        elif self.current_view == "networks":
            self._draw_networks(1, width, content_height)
        elif self.current_view == "health":
            self._draw_health(1, width, content_height)
        elif self.current_view == "optimize":
            self._draw_optimize(1, width, content_height)
        elif self.current_view == "logs":
            self._draw_logs(1, width, content_height)
        
        # 绘制底部状态栏
        self._draw_footer(height - 2, width)
        
        # 绘制消息
        if self.message and self.message_timeout > 0:
            self._draw_message(height // 2, width)
            self.message_timeout -= 1
        
        self.stdscr.refresh()
    
    def _draw_header(self, width):
        """绘制标题栏"""
        views = {
            "containers": "[C]ontainers",
            "images": "[I]mages", 
            "volumes": "[V]olumes",
            "networks": "[N]etworks",
            "health": "[H]ealth",
            "optimize": "[O]ptimize"
        }
        
        header = " DockerCraft - "
        for view, label in views.items():
            if view == self.current_view:
                header += f" {label} "
            else:
                header += f" {label.lower().replace('[', '').replace(']', '')} "
        
        header = header.center(width - 1)[:width - 1]
        self.stdscr.addstr(0, 0, header, curses.color_pair(2) | curses.A_BOLD)
        self.stdscr.addstr(1, 0, "─" * (width - 1), curses.color_pair(4))
    
    def _draw_containers(self, start_y, width, height):
        """绘制容器列表"""
        try:
            containers = self.client.list_containers(all_containers=True)
        except Exception as e:
            self.stdscr.addstr(start_y + 2, 2, f"Error: {str(e)}", curses.color_pair(7))
            return
        
        if not containers:
            self.stdscr.addstr(start_y + 2, 2, "No containers found", curses.color_pair(1))
            return
        
        # 表头
        headers = ["NAME", "IMAGE", "STATUS", "PORTS", "CPU", "MEM"]
        col_widths = [20, 25, 20, 20, 8, 10]
        
        header_line = ""
        for i, h in enumerate(headers):
            header_line += h.ljust(col_widths[i])[:col_widths[i]]
        self.stdscr.addstr(start_y + 1, 2, header_line[:width-4], curses.color_pair(2) | curses.A_BOLD)
        
        # 调整滚动偏移
        if self.selected_idx >= len(containers):
            self.selected_idx = max(0, len(containers) - 1)
        if self.selected_idx < self.scroll_offset:
            self.scroll_offset = self.selected_idx
        if self.selected_idx >= self.scroll_offset + height - 3:
            self.scroll_offset = self.selected_idx - height + 4
        
        # 绘制容器列表
        visible = containers[self.scroll_offset:self.scroll_offset + height - 3]
        for i, container in enumerate(visible):
            row_y = start_y + 2 + i
            if row_y >= start_y + height:
                break
            
            # 状态颜色
            if container.is_running:
                status_color = curses.color_pair(5)  # 绿色
                status_text = "●"
            else:
                status_color = curses.color_pair(7)  # 红色
                status_text = "○"
            
            # 选中高亮
            actual_idx = self.scroll_offset + i
            if actual_idx == self.selected_idx:
                attr = curses.color_pair(9) | curses.A_BOLD
            else:
                attr = curses.color_pair(1)
            
            # 构建行内容
            name = container.name[:18].ljust(20)
            image = container.image[:23].ljust(25)
            status = container.status[:18].ljust(20)
            ports = container.ports[:18].ljust(20) if container.ports else "-".ljust(20)
            cpu = f"{container.cpu_usage:.1f}%".ljust(8) if container.is_running else "-".ljust(8)
            mem = f"{container.mem_percent:.1f}%".ljust(10) if container.is_running else "-".ljust(10)
            
            line = f"{status_text} {name}{image}{status}{ports}{cpu}{mem}"[:width-4]
            self.stdscr.addstr(row_y, 2, line, attr)
            
            # 状态指示器颜色
            if actual_idx == self.selected_idx:
                self.stdscr.addstr(row_y, 3, status_text, status_color | curses.A_BOLD)
    
    def _draw_images(self, start_y, width, height):
        """绘制镜像列表"""
        try:
            images = self.client.list_images()
        except Exception as e:
            self.stdscr.addstr(start_y + 2, 2, f"Error: {str(e)}", curses.color_pair(7))
            return
        
        if not images:
            self.stdscr.addstr(start_y + 2, 2, "No images found", curses.color_pair(1))
            return
        
        headers = ["REPOSITORY", "TAG", "IMAGE ID", "CREATED", "SIZE"]
        header_line = f"{'REPOSITORY':<30}{'TAG':<15}{'IMAGE ID':<15}{'CREATED':<20}{'SIZE':<10}"[:width-4]
        self.stdscr.addstr(start_y + 1, 2, header_line, curses.color_pair(2) | curses.A_BOLD)
        
        if self.selected_idx >= len(images):
            self.selected_idx = max(0, len(images) - 1)
        
        visible = images[self.scroll_offset:self.scroll_offset + height - 3]
        for i, img in enumerate(visible):
            row_y = start_y + 2 + i
            if row_y >= start_y + height:
                break
            
            actual_idx = self.scroll_offset + i
            if actual_idx == self.selected_idx:
                attr = curses.color_pair(9)
            else:
                attr = curses.color_pair(1)
            
            repo = img.repository[:28].ljust(30)
            tag = img.tag[:13].ljust(15)
            img_id = img.short_id[:13].ljust(15)
            created = img.created[:18].ljust(20)
            size = img.size[:8].ljust(10)
            
            line = f"  {repo}{tag}{img_id}{created}{size}"[:width-4]
            self.stdscr.addstr(row_y, 2, line, attr)
    
    def _draw_volumes(self, start_y, width, height):
        """绘制卷列表"""
        try:
            volumes = self.client.list_volumes()
        except Exception as e:
            self.stdscr.addstr(start_y + 2, 2, f"Error: {str(e)}", curses.color_pair(7))
            return
        
        if not volumes:
            self.stdscr.addstr(start_y + 2, 2, "No volumes found", curses.color_pair(1))
            return
        
        headers = ["VOLUME NAME", "DRIVER", "CREATED"]
        header_line = f"{'VOLUME NAME':<40}{'DRIVER':<15}{'CREATED':<25}"[:width-4]
        self.stdscr.addstr(start_y + 1, 2, header_line, curses.color_pair(2) | curses.A_BOLD)
        
        if self.selected_idx >= len(volumes):
            self.selected_idx = max(0, len(volumes) - 1)
        
        visible = volumes[self.scroll_offset:self.scroll_offset + height - 3]
        for i, vol in enumerate(visible):
            row_y = start_y + 2 + i
            if row_y >= start_y + height:
                break
            
            actual_idx = self.scroll_offset + i
            if actual_idx == self.selected_idx:
                attr = curses.color_pair(9)
            else:
                attr = curses.color_pair(1)
            
            name = vol.name[:38].ljust(40)
            driver = vol.driver[:13].ljust(15)
            created = vol.created[:23].ljust(25)
            
            line = f"  {name}{driver}{created}"[:width-4]
            self.stdscr.addstr(row_y, 2, line, attr)
    
    def _draw_networks(self, start_y, width, height):
        """绘制网络列表"""
        try:
            networks = self.client.list_networks()
        except Exception as e:
            self.stdscr.addstr(start_y + 2, 2, f"Error: {str(e)}", curses.color_pair(7))
            return
        
        if not networks:
            self.stdscr.addstr(start_y + 2, 2, "No networks found", curses.color_pair(1))
            return
        
        headers = ["NETWORK ID", "NAME", "DRIVER", "SCOPE"]
        header_line = f"{'NETWORK ID':<15}{'NAME':<25}{'DRIVER':<15}{'SCOPE':<10}"[:width-4]
        self.stdscr.addstr(start_y + 1, 2, header_line, curses.color_pair(2) | curses.A_BOLD)
        
        if self.selected_idx >= len(networks):
            self.selected_idx = max(0, len(networks) - 1)
        
        visible = networks[self.scroll_offset:self.scroll_offset + height - 3]
        for i, net in enumerate(visible):
            row_y = start_y + 2 + i
            if row_y >= start_y + height:
                break
            
            actual_idx = self.scroll_offset + i
            if actual_idx == self.selected_idx:
                attr = curses.color_pair(9)
            else:
                attr = curses.color_pair(1)
            
            net_id = net.short_id[:13].ljust(15)
            name = net.name[:23].ljust(25)
            driver = net.driver[:13].ljust(15)
            scope = net.scope[:8].ljust(10)
            
            line = f"  {net_id}{name}{driver}{scope}"[:width-4]
            self.stdscr.addstr(row_y, 2, line, attr)
    
    def _draw_health(self, start_y, width, height):
        """绘制健康检查视图"""
        self.stdscr.addstr(start_y + 1, 2, "Health Check - Press 'r' to run check", curses.color_pair(2))
        
        # 显示系统健康摘要
        try:
            summary = self.health.get_system_health_summary()
            y = start_y + 3
            
            self.stdscr.addstr(y, 2, f"Total Containers: {summary['total_containers']}", curses.color_pair(1))
            self.stdscr.addstr(y + 1, 2, f"Healthy: ", curses.color_pair(5))
            self.stdscr.addstr(f"{summary['healthy']}", curses.color_pair(5) | curses.A_BOLD)
            self.stdscr.addstr(f"  Warning: ", curses.color_pair(6))
            self.stdscr.addstr(f"{summary['warning']}", curses.color_pair(6) | curses.A_BOLD)
            self.stdscr.addstr(f"  Critical: ", curses.color_pair(7))
            self.stdscr.addstr(f"{summary['critical']}", curses.color_pair(7) | curses.A_BOLD)
            
            self.stdscr.addstr(y + 3, 2, f"Average Health Score: {summary['average_score']}/100", curses.color_pair(2))
            
            status_color = curses.color_pair(5) if summary['system_status'] == 'healthy' else \
                          curses.color_pair(6) if summary['system_status'] == 'warning' else curses.color_pair(7)
            self.stdscr.addstr(y + 4, 2, f"System Status: {summary['system_status'].upper()}", status_color | curses.A_BOLD)
            
        except Exception as e:
            self.stdscr.addstr(start_y + 3, 2, f"Error: {str(e)}", curses.color_pair(7))
    
    def _draw_optimize(self, start_y, width, height):
        """绘制优化建议视图"""
        self.stdscr.addstr(start_y + 1, 2, "Optimization - Press 'r' to analyze", curses.color_pair(2))
        
        try:
            analysis = self.optimizer.analyze()
            y = start_y + 3
            
            self.stdscr.addstr(y, 2, f"Waste Items: {analysis['total_waste_items']}", curses.color_pair(1))
            self.stdscr.addstr(y + 1, 2, f"Estimated Savings: {analysis['estimated_savings']}", curses.color_pair(5))
            self.stdscr.addstr(y + 2, 2, f"Optimization Score: {analysis['optimization_score']}/100", curses.color_pair(6))
            
            y += 4
            self.stdscr.addstr(y, 2, "Top Suggestions:", curses.color_pair(2) | curses.A_BOLD)
            y += 1
            
            for suggestion in analysis['suggestions'][:5]:
                if y >= start_y + height - 1:
                    break
                color = curses.color_pair(7) if suggestion.severity == 'high' else \
                       curses.color_pair(6) if suggestion.severity == 'medium' else curses.color_pair(1)
                text = f"[{suggestion.severity.upper()}] {suggestion.title}"[:width-6]
                self.stdscr.addstr(y, 4, text, color)
                y += 1
                
        except Exception as e:
            self.stdscr.addstr(start_y + 3, 2, f"Error: {str(e)}", curses.color_pair(7))
    
    def _draw_logs(self, start_y, width, height):
        """绘制日志视图"""
        self.stdscr.addstr(start_y + 1, 2, "Container Logs - Press any key to return", curses.color_pair(2))
        
        # 这里简化处理，实际应该显示选中容器的日志
        self.stdscr.addstr(start_y + 3, 2, "Select a container and press 'l' to view logs", curses.color_pair(1))
    
    def _draw_footer(self, y, width):
        """绘制底部状态栏"""
        self.stdscr.addstr(y, 0, "─" * (width - 1), curses.color_pair(4))
        
        help_text = " ↑↓:Navigate | Enter:Action | l:Logs | r:Refresh | h:Help | q:Quit "
        help_text = help_text.center(width - 1)[:width - 1]
        self.stdscr.addstr(y + 1, 0, help_text, curses.color_pair(4))
    
    def _draw_message(self, y, width):
        """绘制消息弹窗"""
        msg = self.message[:width - 4]
        x = (width - len(msg)) // 2
        self.stdscr.addstr(y, x, msg, curses.color_pair(8) | curses.A_BOLD)
    
    def show_message(self, message: str, timeout: int = 30):
        """显示消息"""
        self.message = message
        self.message_timeout = timeout
    
    def handle_input(self, key: int) -> bool:
        """处理键盘输入"""
        # 退出
        if key in (ord('q'), ord('Q'), 27):  # q, Q, ESC
            return False
        
        # 切换视图
        if key in (ord('c'), ord('C')):
            self.current_view = "containers"
            self.selected_idx = 0
            self.scroll_offset = 0
        elif key in (ord('i'), ord('I')):
            self.current_view = "images"
            self.selected_idx = 0
            self.scroll_offset = 0
        elif key in (ord('v'), ord('V')):
            self.current_view = "volumes"
            self.selected_idx = 0
            self.scroll_offset = 0
        elif key in (ord('n'), ord('N')):
            self.current_view = "networks"
            self.selected_idx = 0
            self.scroll_offset = 0
        elif key in (ord('h'), ord('H')):
            self.current_view = "health"
            self.selected_idx = 0
            self.scroll_offset = 0
        elif key in (ord('o'), ord('O')):
            self.current_view = "optimize"
            self.selected_idx = 0
            self.scroll_offset = 0
        
        # 导航
        elif key == curses.KEY_UP:
            self.selected_idx = max(0, self.selected_idx - 1)
        elif key == curses.KEY_DOWN:
            self.selected_idx += 1
        elif key == curses.KEY_PPAGE:  # Page Up
            self.selected_idx = max(0, self.selected_idx - 10)
        elif key == curses.KEY_NPAGE:  # Page Down
            self.selected_idx += 10
        elif key == curses.KEY_HOME:
            self.selected_idx = 0
        elif key == curses.KEY_END:
            self.selected_idx = 9999  # 会被自动限制
        
        # 操作
        elif key in (10, 13):  # Enter
            self._handle_action()
        elif key in (ord('l'), ord('L')):
            self._show_logs()
        elif key in (ord('r'), ord('R')):
            self.show_message("Refreshed!")
        elif key in (ord('s'), ord('S')):
            self._start_container()
        elif key in (ord('p'), ord('P')):
            self._stop_container()
        elif key in (ord('d'), ord('D')):
            self._remove_item()
        
        return True
    
    def _handle_action(self):
        """处理确认操作"""
        if self.current_view == "containers":
            try:
                containers = self.client.list_containers(all_containers=True)
                if 0 <= self.selected_idx < len(containers):
                    container = containers[self.selected_idx]
                    if container.is_running:
                        self.client.stop_container(container.id)
                        self.show_message(f"Stopped: {container.name}")
                    else:
                        self.client.start_container(container.id)
                        self.show_message(f"Started: {container.name}")
            except Exception as e:
                self.show_message(f"Error: {str(e)}")
    
    def _start_container(self):
        """启动容器"""
        if self.current_view == "containers":
            try:
                containers = self.client.list_containers(all_containers=True)
                if 0 <= self.selected_idx < len(containers):
                    container = containers[self.selected_idx]
                    if not container.is_running:
                        self.client.start_container(container.id)
                        self.show_message(f"Started: {container.name}")
            except Exception as e:
                self.show_message(f"Error: {str(e)}")
    
    def _stop_container(self):
        """停止容器"""
        if self.current_view == "containers":
            try:
                containers = self.client.list_containers(all_containers=True)
                if 0 <= self.selected_idx < len(containers):
                    container = containers[self.selected_idx]
                    if container.is_running:
                        self.client.stop_container(container.id)
                        self.show_message(f"Stopped: {container.name}")
            except Exception as e:
                self.show_message(f"Error: {str(e)}")
    
    def _remove_item(self):
        """删除项目"""
        try:
            if self.current_view == "containers":
                containers = self.client.list_containers(all_containers=True)
                if 0 <= self.selected_idx < len(containers):
                    container = containers[self.selected_idx]
                    self.client.remove_container(container.id, force=True)
                    self.show_message(f"Removed: {container.name}")
            elif self.current_view == "images":
                images = self.client.list_images()
                if 0 <= self.selected_idx < len(images):
                    img = images[self.selected_idx]
                    self.client.remove_image(img.id)
                    self.show_message(f"Removed: {img.repository}:{img.tag}")
        except Exception as e:
            self.show_message(f"Error: {str(e)}")
    
    def _show_logs(self):
        """显示日志"""
        if self.current_view == "containers":
            try:
                containers = self.client.list_containers(all_containers=True)
                if 0 <= self.selected_idx < len(containers):
                    container = containers[self.selected_idx]
                    logs = self.client.get_container_logs(container.id, tail=50)
                    # 简化处理：显示前100字符
                    preview = logs[:100].replace("\n", " ")
                    self.show_message(f"Logs: {preview}...")
            except Exception as e:
                self.show_message(f"Error: {str(e)}")
