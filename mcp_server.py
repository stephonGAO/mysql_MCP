#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MySQL MCP Server
使用mcp模块将database.py中的方法暴露为MCP工具
"""

import asyncio
import json
from mcp.server.fastmcp import FastMCP
from database import db_instance


def serialize_result(result):
    """处理JSON序列化问题"""
    if isinstance(result, list):
        return [serialize_item(item) for item in result]
    elif isinstance(result, dict):
        return {key: serialize_item(value) for key, value in result.items()}
    else:
        return serialize_item(result)


def serialize_item(item):
    """序列化单个项目"""
    if hasattr(item, 'decode'):  # bytes
        try:
            return item.decode('utf-8')
        except UnicodeDecodeError:
            try:
                return item.decode('latin1')
            except UnicodeDecodeError:
                return str(item)
    elif hasattr(item, 'isoformat'):  # datetime
        return item.isoformat()
    elif isinstance(item, (dict, list)):
        return serialize_result(item)
    else:
        return item


# 创建MCP服务器实例
server = FastMCP("MySQL MCP Server")


@server.tool()
def get_row_by_id(id: int, table: str = "daily_news_digest"):
    """根据ID获取一条记录"""
    result = db_instance.get_row_by_id(id, table)
    return serialize_result(result)


@server.tool()
def get_rows_by_conditions(conditions: dict, table: str = "daily_news_digest", operator: str = "AND"):
    """根据条件查询多条记录"""
    result = db_instance.get_rows_by_conditions(conditions, table, operator)
    return serialize_result(result)


@server.tool()
def get_row_by_key_value(key: str, value: str, table: str = "daily_news_digest"):
    """根据键值对获取一条记录"""
    result = db_instance.get_row_by_key_value(key, value, table)
    return serialize_result(result)


@server.tool()
def update_value_by_key_with_id(id: int, value: str, key: str = "status"):
    """根据主键id查找到的数据,更新对应列的值"""
    result = db_instance.update_value_by_key_with_id(id, value, key)
    return serialize_result(result)


@server.tool()
def execute_query(sql: str, params: list = None):
    """执行自定义查询SQL"""
    result = db_instance.execute_query(sql, params)
    return serialize_result(result)


@server.tool()
def execute_update(sql: str, params: list = None):
    """执行更新SQL"""
    result = db_instance.execute_update(sql, params)
    return serialize_result(result)


@server.tool()
def list_tables():
    """列出所有表"""
    result = db_instance.list_tables()
    return serialize_result(result)


@server.tool()
def get_table_structure(table: str):
    """获取表结构"""
    result = db_instance.execute_query(f"DESCRIBE {table}")
    return serialize_result(result)


@server.resource("mysql://schema")
def get_database_schema():
    """MySQL数据库schema信息"""
    tables = db_instance.list_tables()
    schema = {}
    for table in tables:
        structure = db_instance.execute_query(f"DESCRIBE {table}")
        schema[table] = structure
    return json.dumps(serialize_result(schema), indent=2, ensure_ascii=False)


if __name__ == "__main__":
    server.run()
