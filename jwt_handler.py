from datetime import datetime, timedelta
from jose import jwt, JWTError

# 秘密鍵 (本番環境では環境変数などから取得し、安全に管理する必要があります)
SECRET_KEY = "your-very-secret-key"  # この鍵がトークンの署名に使われます
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """ペイロードデータからJWTトークンを生成する"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    # 期限切れ時刻 'exp' をペイロードに追加
    to_encode.update({"exp": expire})
    
    # トークンをエンコード
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> dict | None:
    """JWTトークンを検証し、ペイロードをデコードする"""
    try:
        # トークンをデコードし、署名検証と期限切れチェックを行う
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError as e:
        # トークンが無効または期限切れ
        print(f"JWT Verification Error: {e}")
        return None