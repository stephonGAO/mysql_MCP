import os
import xml.etree.ElementTree as ET
import sys
import argparse




def parse_db_args():
    """解析数据库连接命令行参数"""
    parser = argparse.ArgumentParser(description='MySQL MCP Server Database Configuration')

    # MySQL 连接参数，设置默认值
    parser.add_argument('--mysql-host', default='xxx', help='MySQL host')
    parser.add_argument('--mysql-port', type=int, default=3306, help='MySQL port')
    parser.add_argument('--mysql-database', default='xxx', help='MySQL database name')
    parser.add_argument('--mysql-user', default='xxx', help='MySQL username')
    parser.add_argument('--mysql-password', default='xxx', help='MySQL password')

    return parser.parse_args()

def get_base_path():
    try:
        if getattr(sys, 'frozen', False):  
            # 程序是打包后的（例如 exe）
            return os.path.dirname(sys.executable)
        else:
            # 程序是源码运行的
            return os.path.dirname(os.path.abspath(__file__))
    except Exception as e:
        print(f"获取基础路径失败: {e}")
        return os.getcwd()
# 从外部XML文件加载配置
try:
    config_path = os.path.join(get_base_path(), 'config_settings.xml')
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"配置文件 {config_path} 不存在")
    
    config_tree = ET.parse(config_path)
    config_root = config_tree.getroot()
except Exception as e:
    print(f"加载配置文件失败: {e}")
    print("请确保config_settings.xml与程序在同一目录")
    raise




# 调试运行，不提交
DebugRun = config_root.find('DebugRun').text.lower() == 'true'

# 解析数据库连接参数
db_args = parse_db_args()

# MySQL 配置 - 从命令行参数获取，如果没有提供则使用默认值
MYSQL_HOST = db_args.mysql_host
MYSQL_PORT = db_args.mysql_port
MYSQL_DATABASE = db_args.mysql_database
MYSQL_USER = db_args.mysql_user
MYSQL_PASSWORD = db_args.mysql_password
# 数据库连接池大小
POOL_SIZE = int(config_root.find('POOL_SIZE').text)  # 连接池大小，从配置文件读取



# 日志配置
LOG_DIR = os.path.join(get_base_path(), 'logs') # 日志目录
MAX_SIZE_MB = 5  # 单个日志文件最大大小(MB)
BACKUP_COUNT = 10  # 保留的备份日志文件数量



