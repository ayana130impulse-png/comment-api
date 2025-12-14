from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import comments
from routers.comments import security 
# ★ 修正: dbモジュールからインポート (DB_FILEは不要)
from db import create_connection, initialize_db

# FastAPIアプリケーションのインスタンスを作成
app = FastAPI(
    title="コメントAPI", 
    version="1.0.0", 
    description="コメントAPIの詳細仕様書",
    # ★ OpenAPIのセキュリティ設定を明示的に追加 (右上のAuthorizeボタンのため) ★
    openapi_extra={
        "security": [{"JWT (Bearer)": []}],
        "components": {
            "securitySchemes": {
                "JWT (Bearer)": {
                    "type": "http",
                    "scheme": "bearer",
                    "bearerFormat": "JWT"
                }
            }
        }
    }
)

# --- DB接続と初期化 ---
@app.on_event("startup")
def startup_event():
    """アプリケーション起動時にDBを初期化する"""
    conn = create_connection()
    if conn:
        initialize_db(conn)
        conn.close()

# --- CORSミドルウェアの追加 ---
# Swagger UI（ブラウザ）からのリクエストを許可
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    
    allow_credentials=True, 
    allow_methods=["*"],    
    allow_headers=["*"],    
)
# -----------------------------

# コメントルーターをアプリケーションに組み込む
app.include_router(comments.router)

# 起動コマンド: uvicorn main:app --reload