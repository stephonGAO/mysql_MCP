import signal
import sys
import io

# 强制设置标准输入输出为UTF-8，解决Windows下可能的乱码问题
sys.stdin = io.TextIOWrapper(sys.stdin.buffer, encoding='utf-8')
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from log_utils import log_message
from database import db_instance
from mcp_server import server

def main():
    log_message("MySQL MCP服务已启动...")
    # 直接运行mcp服务器
    server.run()

def shutdown():
    log_message("系统关闭中...", True)
    # 关闭数据库连接池
    db_instance.close()

# 全局异常处理器
def global_exception_handler(exc_type, exc_value, exc_traceback):
    log = f"未捕获异常: {exc_type.__name__}: {exc_value}"
    log_message(log, True)
    # send_group_warning(log, "")

# 注册信号处理
def signal_handler(sig, frame):
    log_message(f"接收到信号 {sig}，开始关闭系统")
    shutdown()
    sys.exit(0)

if __name__ == "__main__":
    # 注册信号处理
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # 设置全局异常处理器
    sys.excepthook = global_exception_handler

    log_message("MySQL MCP服务启动中...")

    try:
        main()
    except KeyboardInterrupt:
        shutdown()
    except Exception as e:
        log_message(f"服务异常退出: {e}", True)
        shutdown()
