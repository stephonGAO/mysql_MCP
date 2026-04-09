# MySQL MCP Server

MySQL MCP Server 是一个基于 Model Context Protocol (MCP) 的服务器，将 MySQL 数据库操作暴露为标准化的工具接口。该服务器允许 MCP 客户端（如 Claude Desktop）通过标准协议与 MySQL 数据库进行交互。

## 功能特性

- **数据库查询工具**：提供多种查询方法，包括按ID查询、条件查询、键值查询等
- **数据库更新工具**：支持数据更新和自定义SQL执行
- **表结构管理**：可以列出所有表和查看表结构
- **连接池管理**：使用连接池提高性能和稳定性
- **UTF-8 支持**：完整的中文字符支持
- **日志记录**：详细的操作日志记录
- **错误处理**：完善的异常处理和警告机制

## 可用工具

### 查询工具
- `get_row_by_id` - 根据ID获取单条记录
- `get_rows_by_conditions` - 根据多个条件查询多条记录
- `get_row_by_key_value` - 根据键值对获取单条记录
- `execute_query` - 执行自定义SELECT查询

### 更新工具
- `update_value_by_key_with_id` - 根据ID更新指定字段值
- `execute_update` - 执行自定义UPDATE/INSERT/DELETE语句

### 管理工具
- `list_tables` - 列出数据库中所有表
- `get_table_structure` - 获取指定表的结构信息

### 资源
- `mysql://schema` - 提供完整的数据库schema信息

## 安装依赖

```bash
pip install mysql-connector-python
```

## 配置

### 数据库连接配置

可以通过命令行参数配置数据库连接信息：

```bash
python main.py --mysql-host 你的主机地址 --mysql-port 端口号 --mysql-database 数据库名 --mysql-user 用户名 --mysql-password 密码
```

参数说明：
- `--mysql-host`: MySQL服务器地址
- `--mysql-port`: MySQL端口号（默认：3306）
- `--mysql-database`: 数据库名称
- `--mysql-user`: 用户名
- `--mysql-password`: 密码

### XML配置文件

项目根目录下的 `config_settings.xml` 文件包含其他配置：

```xml
<config>
  <DebugRun>True</DebugRun>
  <POOL_SIZE>4</POOL_SIZE>
</config>
```

- `DebugRun`: 是否为调试模式
- `POOL_SIZE`: 数据库连接池大小

## MCP客户端配置

### Claude Desktop 配置

在 Claude Desktop 的配置文件中添加服务器配置：

**Windows路径**: `%APPDATA%\Claude\cline_mcp_settings.json`

**macOS路径**: `~/Library/Application Support/Claude/cline_mcp_settings.json`

**Linux路径**: `~/.config/Claude/cline_mcp_settings.json`

在 `mcpServers` 对象中添加以下配置：

```json
{
  "mcpServers": {
    "mysql-mcp": {
      "autoApprove": [],
      "disabled": false,
      "timeout": 60,
      "type": "stdio",
      "command": "python",
      "args": [
        "c:/Users/Administrator/Desktop/MyWork2/MysqlMCP/main.py",
        "--mysql-host",
        "{服务器地址}",
        "--mysql-port",
        "3306",
        "--mysql-database",
        "{数据库名}",
        "--mysql-user",
        "{用户名}",
        "--mysql-password",
        "{密码}"
      ]
    }
  }
}
```

### 配置说明

- `autoApprove`: 自动批准的工具列表（留空表示需要手动批准）
- `disabled`: 是否禁用服务器（false表示启用）
- `timeout`: 超时时间（秒）
- `type`: 服务器类型（stdio表示标准输入输出通信）
- `command`: 执行命令
- `args`: 命令参数，包含Python路径和数据库连接参数

### 自定义配置示例

根据你的实际环境修改数据库连接参数：

```json
{
  "mysql-mcp": {
    "autoApprove": ["list_tables", "get_table_structure"],
    "disabled": false,
    "timeout": 30,
    "type": "stdio",
    "command": "python3",
    "args": [
      "/path/to/your/project/main.py",
      "--mysql-host",
      "localhost",
      "--mysql-port",
      "3306",
      "--mysql-database",
      "your_database",
      "--mysql-user",
      "your_username",
      "--mysql-password",
      "your_password"
    ]
  }
}
```

## 使用方法

1. 启动 Claude Desktop
2. 在聊天中可以使用以下类型的查询：

### 查询示例

```
帮我查询ID为123的记录
```

```
查询状态为'active'的所有用户
```

```
列出数据库中的所有表
```

```
查看user表的结构
```

### 更新示例

```
更新ID为123的记录状态为'completed'
```

```
执行SQL: UPDATE users SET status='active' WHERE created_at < '2024-01-01'
```

## 日志

日志文件存储在 `logs/` 目录下，按日期分割，每天生成一个日志文件。日志包含时间戳、文件名、函数名和消息内容。

## 错误处理

- 数据库连接失败时会自动重试
- SQL执行错误会被记录到日志
- 严重错误会触发警告机制（需要配置警告接收服务）

## 注意事项

- 确保MySQL服务器允许远程连接
- 检查数据库用户权限
- 生产环境建议修改默认密码
- 定期检查日志文件大小，避免磁盘空间不足

## 许可证

本项目采用 MIT 许可证。
