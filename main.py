import psutil
import datetime
import platform

from core.plugin import BasePlugin, logger, register
from core.chat.message_utils import KiraMessageBatchEvent


def _get_size(bytes_val: int) -> str:
    """转换数据单位"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_val < 1024.0:
            return f"{bytes_val:.2f} {unit}"
        bytes_val /= 1024.0
    return f"{bytes_val:.2f} PB"


def _get_system_info() -> str:
    """收集系统信息"""
    # CPU
    cpu_percent = psutil.cpu_percent(interval=1)
    cpu_cores = psutil.cpu_count(logical=True)

    # 内存
    memory = psutil.virtual_memory()
    memory_total = _get_size(memory.total)
    memory_percent = memory.percent

    # 磁盘
    disk = psutil.disk_usage('/')
    disk_total = _get_size(disk.total)
    disk_percent = disk.percent

    # 网络
    net_io = psutil.net_io_counters()
    net_sent = _get_size(net_io.bytes_sent)
    net_recv = _get_size(net_io.bytes_recv)

    # 系统启动时间
    boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
    boot_time_str = boot_time.strftime("%Y-%m-%d %H:%M:%S")

    # 进程数
    process_count = len(psutil.pids())

    # 网络连接数
    connections_count = len(psutil.net_connections())

    # 操作系统
    system = f"{platform.system()} {platform.release()}"

    # 构建输出
    lines = [
        f"CPU 使用率: {cpu_percent:.1f}%",
        f"CPU 核心数: {cpu_cores}",
        f"内存总量: {memory_total}",
        f"内存使用率: {memory_percent:.1f}%",
        f"磁盘总量: {disk_total}",
        f"磁盘使用率: {disk_percent:.1f}%",
        f"网络发送: {net_sent}",
        f"网络接收: {net_recv}",
        f"系统启动时间: {boot_time_str}",
        f"当前运行进程数: {process_count}",
        f"当前网络连接数: {connections_count}",
        f"系统: {system}",
    ]
    return "\n".join(lines)


class SysInfoPlugin(BasePlugin):
    def __init__(self, ctx, cfg: dict):
        super().__init__(ctx, cfg)
        # 预留配置扩展（目前无配置项）
        self.enabled = cfg.get("enabled", True)

    async def initialize(self):
        logger.info("SysInfoPlugin 初始化完成，已注册 get_sysinfo 工具")
        # 检查 psutil 是否可用（通常已安装）
        if not self._check_psutil():
            logger.warning("psutil 模块未安装，系统信息功能将不可用")

    async def terminate(self):
        logger.info("SysInfoPlugin 已终止")

    def _check_psutil(self) -> bool:
        try:
            psutil.cpu_percent(interval=0.1)
            return True
        except Exception:
            return False

    @register.tool(
        name="get_sysinfo",
        description="获取机器人所在服务器的系统资源占用情况，包括 CPU、内存、磁盘、网络等。",
        params={
            "type": "object",
            "properties": {},
            "required": []
        }
    )
    async def get_sysinfo(self, event: KiraMessageBatchEvent) -> str:
        """返回系统信息"""
        try:
            info = _get_system_info()
            logger.debug("系统信息已获取")
            return info
        except Exception as e:
            logger.error(f"获取系统信息失败: {e}")
            return f"获取系统信息时出错：{str(e)}"