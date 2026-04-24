# OA 系统

一个基于 Python + Flask + Vue 3 + Element Plus 的办公自动化系统，主要包含文件处理和请假审批两大模块。

## 项目结构

```
oa-system/
├── backend/            # 后端代码
│   ├── models/         # 数据库模型
│   ├── resources/      # API 资源
│   ├── services/       # 业务逻辑
│   ├── utils/          # 工具函数
│   ├── database.py     # 数据库连接
│   ├── main.py         # 主应用
│   └── requirements.txt # 依赖包
├── frontend/           # 前端代码
│   ├── src/            # 源代码
│   │   ├── views/      # 页面组件
│   │   ├── components/ # 通用组件
│   │   ├── api/        # API 封装
│   │   ├── router/     # 路由配置
│   │   └── assets/     # 静态资源
│   ├── public/         # 公共文件
│   ├── index.html      # 入口 HTML
│   ├── package.json    # 前端依赖
│   └── vite.config.js  # Vite 配置
└── README.md           # 项目说明
```

## 技术栈

- **后端**: Python 3.9+, Flask, SQLAlchemy, JWT
- **前端**: Vue 3, Element Plus, Vue Router, Axios, ECharts
- **数据库**: SQLite (本地开发)

## 功能特点

1. **用户与角色管理**
   - 三种角色：普通员工、部门主管、HR
   - 基于 JWT 的身份认证

2. **文件处理模块**
   - 支持上传、下载、删除文件
   - 文件类型分类：请假附件、公司制度、公告文件
   - 权限控制：员工只能看到自己的文件，主管可以看到本部门文件，HR 可以看到所有文件

3. **请假审批流程**
   - 请假类型：年假、病假、事假
   - 审批流程：员工提交 → 主管审批 → HR 备案
   - 审批历史记录

4. **消息通知**
   - 系统内消息通知
   - 未读消息提示

5. **仪表盘**
   - 员工：已请假天数统计
   - 主管：待审批数量
   - HR：月度请假趋势图

## 安装和运行

### 后端安装

1. 进入后端目录：
   ```bash
   cd oa-system/backend
   ```

2. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```

3. 运行后端服务：
   ```bash
   uvicorn main:app --reload
   ```
   后端服务将在 http://localhost:8000 运行

### 前端安装

1. 进入前端目录：
   ```bash
   cd oa-system/frontend
   ```

2. 安装依赖：
   ```bash
   npm install
   ```

3. 运行前端开发服务器：
   ```bash
   npm run dev
   ```
   前端服务将在 http://localhost:3000 运行

## 初始数据

系统启动时会自动创建以下初始数据：

### 角色
- employee: 普通员工
- manager: 部门主管
- hr: 人力资源

### 部门
- 技术部
- 市场部
- 人力资源部

### 用户
| 用户名 | 密码 | 姓名 | 角色 | 部门 |
| ------ | ---- | ---- | ---- | ---- |
| employee1 | 123456 | 张三 | 普通员工 | 技术部 |
| manager1 | 123456 | 李四 | 部门主管 | 技术部 |
| employee2 | 123456 | 王五 | 普通员工 | 市场部 |
| manager2 | 123456 | 赵六 | 部门主管 | 市场部 |
| hr1 | 123456 | 孙七 | HR | 人力资源部 |

## 接口文档

后端 API 接口文档可在启动服务后访问：http://localhost:8000/docs

## 注意事项

1. 本项目使用 SQLite 作为数据库，适合本地开发和测试。
2. 生产环境部署时建议使用 PostgreSQL 或 MySQL 数据库。
3. 本项目的 JWT 密钥使用了默认值，生产环境应使用安全的密钥。
4. 文件上传功能使用了本地存储，生产环境应使用云存储服务。
