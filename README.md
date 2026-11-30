# 🚀 AI 应用通用后端服务底座 (FastAPI + MySQL + JWT + Redis + RAG + Docker)

基于 FastAPI 构建的现代化、模块化后端服务。本项目从零搭建，涵盖分层架构、OAuth2 + JWT 用户认证、MySQL 持久化、Redis 缓存优化、DeepSeek 大模型 API 集成、轻量级 RAG 检索增强问答与 Docker 容器化部署，具备完善的工业级开发规范。

## 🛠 技术栈
* **语言**: Python 3.12
* **后端框架**: FastAPI, SQLAlchemy, Pydantic
* **数据库**: MySQL 8.0
* **缓存中间件**: Redis (接口缓存优化)
* **认证与安全**: OAuth2 + JWT, Passlib (Bcrypt 密码哈希)
* **AI 集成**: DeepSeek API, 基于 `jieba` + `TF-IDF` 的轻量级 RAG 检索
* **测试与部署**: Pytest (独立内存数据库隔离), Docker

## 🔐 核心功能设计
1. **安全认证与权限隔离**：基于 OAuth2 + JWT 实现注册登录，密码使用 Bcrypt 哈希加密；通过 `get_current_user` 依赖注入拦截接口，实现用户数据隔离。
2. **Redis 缓存优化**：在 `/users/me` 接口引入 Redis 缓存层，设置过期时间防止缓存雪崩，大幅降低 MySQL 读压力。
3. **轻量级 RAG 知识库**：本地文档切块后，使用 `TF-IDF` 稀疏检索与余弦相似度匹配，检索相关知识拼入 Prompt 交由 DeepSeek 生成，支持原文溯源，有效抑制模型幻觉。
4. **容器化交付**：编写 Dockerfile，打通宿主机 MySQL 与 Redis 通信，实现一键部署。

## 📂 项目结构
```text
├── app/
│   ├── crud.py          # 数据库操作逻辑
│   ├── database.py      # MySQL 连接与 ORM 配置
│   ├── dependencies.py  # 全局依赖 (JWT解析与获取当前用户)
│   ├── main.py          # 路由入口与 API
│   ├── models.py        # SQLAlchemy 数据表模型
│   ├── rag.py           # RAG检索增强生成模块
│   ├── redis_client.py  # Redis 缓存客户端
│   ├── schemas.py       # Pydantic 参数校验
│   └── security.py      # JWT 生成与密码哈希逻辑
├── knowledge.txt        # RAG测试知识库
├── test_main.py         # 自动化接口测试
├── requirements.txt     # 依赖清单
├── Dockerfile           # 容器构建文件
└── README.md
🚀 快速启动
安装依赖：pip install -r requirements.txt

配置 MySQL 和 Redis（代码中默认连本地 6379 端口）。

启动服务：uvicorn app.main:app --reload

访问文档：http://127.0.0.1:8000/docs

📸 运行效果展示
1. OAuth2 身份认证 (Swagger 绿锁)
https://./assets/auth.png

2. 用户信息鉴权隔离
https://./assets/user.png

3. AI 大模型接口调用
https://./assets/chat.png

4. Docker 容器化部署
https://./assets/docker_run.png

5. 接口联调测试
https://./assets/api_test.png

6. MySQL 数据持久化 (密码哈希存储)
https://./assets/mysql.png

7. Redis 缓存命中测试
(如果你截了 Redis 的终端图，可以把图传到 assets 文件夹，然后把下面这行的注释去掉)

<!-- ![Redis运行](./assets/redis.png) -->
