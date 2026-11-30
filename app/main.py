from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app import crud, schemas, models
from app.database import engine, get_db
from app.security import verify_password, create_access_token
from app.redis_client import redis_client
import json
import requests

# 1. 导入刚才抽离出来的鉴权依赖
from app.dependencies import get_current_user, oauth2_scheme

# 2. 导入 RAG 模块
from app import rag

# 创建数据库表
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# 3. 挂载 RAG 路由 (必须在 app = FastAPI() 之后)
app.include_router(rag.router)

# ==================== 以下为原有接口 ====================

# 注册接口
@app.post("/register", response_model=schemas.UserResponse, tags=["认证"])
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):
    db_user = crud.get_user_by_email(db, email=user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="该邮箱已被注册")
    return crud.create_user(db=db, user=user)

# 登录接口
@app.post("/login", tags=["认证"])
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = crud.get_user_by_email(db, email=form_data.username)
    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=400, detail="邮箱或密码错误")

    access_token = create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# 受保护的用户信息接口
@app.get("/users/me", response_model=schemas.UserResponse, tags=["用户管理"])
def read_users_me(current_user: models.User = Depends(get_current_user)):
    # 1. 尝试从 Redis 中获取缓存
    cache_key = f"user_info:{current_user.email}"
    cached_data = redis_client.get(cache_key)

    if cached_data:
        print(f">>> 命中 Redis 缓存！直接返回数据。")
        return json.loads(cached_data)

    print(f">>> 未命中缓存，从 MySQL 查询数据并写入 Redis。")

    # 2. 如果 Redis 没有，则组装返回数据（这是 MySQL 查出来的）
    user_data = {
        "id": current_user.id,
        "email": current_user.email,
        "name": current_user.name
    }

    # 3. 写入 Redis，并设置过期时间为 60 秒 (防止缓存雪崩)
    redis_client.setex(
        name=cache_key,
        time=60,
        value=json.dumps(user_data)
    )

    return user_data

# 受保护的 AI 对话接口
@app.post("/chat", tags=["AI 对话"])
def chat_with_ai(request: schemas.ChatRequest, current_user: models.User = Depends(get_current_user)):
    # ⚠️ 填上你真实的 DeepSeek Key
    API_KEY ="sk-60e53f9132214d64b28a445ff3d35ce2"
    url = "https://api.deepseek.com/chat/completions"
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    data = {"model": "deepseek-chat", "messages": [{"role": "user", "content": request.prompt}]}

    try:
        response = requests.post(url, headers=headers, json=data, timeout=30)
        response.raise_for_status()
        return {"answer": response.json()["choices"][0]["message"]["content"]}
    except Exception as e:
        return {"error": str(e)}