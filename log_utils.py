import os
import sys
import datetime
import inspect
import multiprocessing
import colorama
from config import LOG_DIR, MAX_SIZE_MB, BACKUP_COUNT
colorama.init()



def log_message(
    message: str,
    errMessage: bool = False,

) -> None:
    """
    记录日志消息到文件和终端
    Args:
        message: 日志消息内容
        errMessage: 是否为错误消息，默认为False
    """
    

    
 
    
    try:
        filename =  datetime.datetime.now().strftime("%Y_%m_%d") + ".txt"
        #log_file = os.path.join(LOG_DIR, filename)
        log_file = os.path.join(LOG_DIR, filename)  # 使用平台作为子目录
        
        # 获取调用者信息（更健壮的方式）
        try:
            caller_frame = inspect.stack()[1]
            filename = os.path.basename(caller_frame.filename).split('.')[0]  # 获取文件名，不包含扩展名
            function_name = caller_frame.function
        except (IndexError, AttributeError):
            filename = "unknown"
            function_name = "unknown"
        
        # 检查日志文件大小并轮转
        if os.path.exists(log_file):
            file_size = os.path.getsize(log_file) / (1024 * 1024)  # MB
            if file_size > MAX_SIZE_MB:
                rotate_logs(log_file, BACKUP_COUNT)
        
        # 确保日志目录存在
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        
        # 构造并记录日志
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
      
            
        log_entry = f"[{timestamp}],{filename},{function_name},{message}\n"
        if  errMessage:
            log_entry = f"[{timestamp}],[ERROR],{filename},{function_name},{message}\n"
        
            
        # 写入日志文件
        with open(log_file, "a", encoding="utf-8-sig", errors="replace") as f:
            f.write(log_entry)
        
        # 根据级别打印到终端 (改为输出到stderr以避免干扰MCP协议)
        if errMessage == True:
            print(f"{colorama.Fore.RED}{log_entry}{colorama.Style.RESET_ALL}", end="", file=sys.stderr)  # 红色
            #print(f"\033[93m{log_entry}\033[0m", end="")  # 黄色
        else:
            print(log_entry, end="", file=sys.stderr)
            
    except Exception as e:
        print(f"日志记录失败: {str(e)}", file=sys.stderr)

def rotate_logs(log_file: str, backup_count: int) -> None:
    """日志文件轮转"""
    try:
        if backup_count <= 0:
            return
        
        log_file = log_file.split('.')[0]  # 去掉扩展名
            
        # 删除最旧的备份
        oldest_backup = f"{log_file}.{backup_count}"
        if os.path.exists(oldest_backup):
            os.remove(oldest_backup)
        
        # 重命名现有备份文件
        for i in range(backup_count - 1, 0, -1):
            src = f"{log_file}_{i}.txt"
            if os.path.exists(src):
                os.rename(src, f"{log_file}_{i + 1}.txt")
        
        # 重命名当前日志文件
        os.rename(log_file, f"{log_file}_1.txt")
    except Exception as e:
        print(f"日志轮转失败: {str(e)}", file=sys.stderr)
