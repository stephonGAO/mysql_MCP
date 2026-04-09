import mysql.connector
import mysql.connector.pooling
from mysql.connector import Error
from config import MYSQL_HOST, MYSQL_PORT, MYSQL_DATABASE, MYSQL_USER, MYSQL_PASSWORD, POOL_SIZE
from log_utils import log_message
import time

class Database:
    def __init__(self):
        self.pool = self._create_connection_pool()
    
    def _create_connection_pool(self):
        """创建数据库连接池"""
        try:
            pool = mysql.connector.pooling.MySQLConnectionPool(
                pool_name="complaint_pool",
                pool_size=POOL_SIZE,  # 连接池大小设置为POOL_SIZE，从配置文件读取
                host=MYSQL_HOST,
                port=MYSQL_PORT,
                database=MYSQL_DATABASE,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                connection_timeout=30,
                pool_reset_session=True,
                charset='utf8mb4',  # 设置字符集
                use_unicode=True,   # 使用Unicode
                collation='utf8mb4_unicode_ci'  # 设置排序规则
            )
            log_message("数据库连接池创建成功")
            return pool
        except Error as e:
            log_message(f"数据库连接池创建失败: {e}", True)
            return None
    
    def _get_connection(self, retry_count=3):
        """从连接池获取连接，支持重试机制"""
        if not self.pool:
            # 如果连接池不存在，尝试重新创建
            self.pool = self._create_connection_pool()
            if not self.pool:
                return None
        
        try:
            connection = self.pool.get_connection()
            # 设置连接字符集为UTF-8
            cursor = connection.cursor()
            cursor.execute("SET NAMES utf8mb4")
            # 简单的心跳检查，保持连接活跃，并读取所有结果
            cursor.execute("SELECT 1")
            cursor.fetchall()  # 读取所有结果，避免"Unread result found"错误
            cursor.close()

            return connection
        except Error as e:     
            # 如果还有重试次数，尝试重新创建连接池并重试
            if retry_count > 0:
                time.sleep(1)
                log_message(f"获取连接失败，尝试重新创建连接池并重试... ({retry_count}次剩余)")
                self.pool = self._create_connection_pool()
                return self._get_connection(retry_count - 1)
            
            log_message(f"数据库连接失败！错误: {e}", True)
            return None
    
    def get_row_by_id(self, id, table='daily_news_digest'):
        """根据ID获取详情"""
        connection = self._get_connection()
        if not connection:
            return None

        cursor = None
        try:
            cursor = connection.cursor(dictionary=True)
            # 设置连接字符集
            cursor.execute("SET NAMES utf8mb4")
            query = f"SELECT * FROM {table} WHERE id = %s"
            cursor.execute(query, (id,))
            result = cursor.fetchone()
            return result
        except Error as e:
            log_message(f'查询"{id}"详情失败: {e}', True)
            return None
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()  # 将连接归还给连接池

    def get_rows_by_conditions(self, conditions=None, table='daily_news_digest', operator='AND'):
        """根据多条件查询指定表"""
        if not conditions or not isinstance(conditions, dict):
            return []

        connection = self._get_connection()
        if not connection:
            return []

        cursor = None
        try:
            cursor = connection.cursor(dictionary=True)
            where_parts = []
            params = []
            for col, val in conditions.items():
                where_parts.append(f"`{col}` = %s")
                params.append(val)
            where_clause = f" WHERE {f' {operator} '.join(where_parts)}" if where_parts else ""
            query = f"SELECT * FROM {table}{where_clause}"
            cursor.execute(query, tuple(params))
            results = cursor.fetchall()
            return results
        except Error as e:
            log_message(f'多条件查询失败: {e}', True)
            return []
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()  # 将连接归还给连接池

    def get_row_by_key_value(self, key, value, table='daily_news_digest'):
        """根据ID获取详情"""
        connection = self._get_connection()
        if not connection:
            return None

        cursor = None
        try:
            cursor = connection.cursor(dictionary=True)
            query = f"SELECT * FROM {table} WHERE {key} = %s"
            cursor.execute(query, (value,))
            result = cursor.fetchone()
            return result
        except Error as e:
            log_message(f'查询"{key}={value}"详情失败: {e}', True)
            return None
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()  # 将连接归还给连接池

                
    
    def update_value_by_key_with_Id(self, id, value, key='status'):
        """更新状态"""
        connection = self._get_connection()
        if not connection:
            return False

        cursor = None
        try:
            cursor = connection.cursor()
            query = f"UPDATE legal_letter SET `{key}` = %s WHERE id = %s"
            cursor.execute(query, (value, id))

            connection.commit()
            #log_message(f"更新数据完成: {id}:{value}")
            return cursor.rowcount > 0
        except Error as e:
            log_message(f"更新数据失败: {e}", True)
            return False
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()  # 将连接归还给连接池

    
    def execute_query(self, sql, params=None):
        """执行自定义查询SQL语句"""
        connection = self._get_connection()
        if not connection:
            return []

        cursor = None
        try:
            cursor = connection.cursor(dictionary=True)
            cursor.execute(sql, params or ())
            results = cursor.fetchall()
            return results
        except Error as e:
            log_message(f'执行查询失败: {e}', True)
            return []
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    def execute_update(self, sql, params=None):
        """执行自定义更改SQL语句（INSERT/UPDATE/DELETE）"""
        connection = self._get_connection()
        if not connection:
            return False

        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute(sql, params or ())
            connection.commit()
            return cursor.rowcount
        except Error as e:
            log_message(f'执行更改失败: {e}', True)
            return False
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    def list_tables(self):
        """列出数据库中所有表的名称"""
        connection = self._get_connection()
        if not connection:
            return []

        cursor = None
        try:
            cursor = connection.cursor()
            cursor.execute("SHOW TABLES")
            results = cursor.fetchall()
            tables = [row[0] for row in results]
            return tables
        except Error as e:
            log_message(f'列出表失败: {e}', True)
            return []
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    def close(self):
        """关闭连接池并释放所有连接"""
        if self.pool:
            try:
                # MySQL连接池没有close()方法，我们只需要将pool设置为None
                # 连接池会在垃圾回收时自动关闭所有连接
                log_message("数据库连接池已关闭")
            except Exception as e:
                log_message(f"关闭数据库连接池时发生错误: {e}", True)
            finally:
                self.pool = None

# 单例数据库实例
db_instance = Database()
