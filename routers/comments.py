from fastapi import APIRouter, Depends, HTTPException, status, Path
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Annotated
from datetime import datetime
from uuid import uuid4

from jwt_handler import decode_access_token 
# ★ 修正: get_user_info_by_id をインポート ★
from db import create_connection, save_comment, get_user_info_by_id

from schemas.comments import (
    CommentCreateRequest, 
    SuccessResponse, 
    ErrorResponse, 
    CommentDetailResponse, 
    UserInCommentResponse
)

# --- 認証（Security: JWT/Bearer）の定義 ---
security = HTTPBearer(description="JWTトークンが必要です。", scheme_name="JWT (Bearer)")

async def get_current_user_id(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]
) -> int:
    """JWTトークンを検証し、認証済みのユーザーIDを取得する"""
    
    token = credentials.credentials
    payload = decode_access_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error_code": "40101", "message": "認証に失敗しました（無効なトークン）。"},
        )
        
    user_id = payload.get("user_id")
    
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error_code": "40101", "message": "認証に失敗しました（ユーザーIDがペイロードにありません）。"},
        )
        
    try:
        return int(user_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error_code": "40101", "message": "認証に失敗しました（ユーザーIDの形式が不正です）。"},
        )


router = APIRouter(
    tags=["Comments"], 
    prefix="/posts" 
)

# --- POST /posts/{post_id}/comments のエンドポイント ---
@router.post(
    "/{post_id}/comments",
    summary="コメント作成",
    description="指定の投稿にコメントを追加します。",
    status_code=status.HTTP_200_OK,
    response_model=SuccessResponse, 
    responses={
        400: {"model": ErrorResponse, "description": "バリデーションエラー"},
        401: {"model": ErrorResponse, "description": "認証エラー"},
        500: {"model": ErrorResponse, "description": "サーバ内部エラー"},
    }
)
async def create_comment(
    post_id: Annotated[int, Path(..., description="コメント対象の投稿ID", gt=0)],
    comment_data: CommentCreateRequest,
    current_user_id: Annotated[int, Depends(get_current_user_id)] 
):
    
    conn = None
    new_comment_id = None
    try:
        # 1. DB接続を確立
        conn = create_connection() 
        if conn is None:
            raise Exception("データベース接続に失敗しました。PostgreSQLサーバーを確認してください。")

        # 2. ★ ユーザー情報をDBから取得（モック解除） ★
        user_info_dict = get_user_info_by_id(conn, current_user_id)
        
        if user_info_dict is None:
            # ユーザーが存在しない場合は認証失敗とみなす
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail={"error_code": "40102", "message": "認証されたユーザーIDが存在しません。"},
            )
            
        # DBから取得した情報でPydanticモデルを作成
        mock_user_info = UserInCommentResponse(
            user_id=user_info_dict['user_id'],
            user_name=user_info_dict['user_name'],
            user_handle=user_info_dict['user_handle']
        )
        
        # 3. コメントデータをDBに挿入し、DB生成IDを取得
        current_time_dt = datetime.now()
        current_time_str = current_time_dt.strftime("%Y-%m-%d %H:%M:%S")
        
        new_comment_id = save_comment(
            conn, 
            post_id, 
            current_user_id, 
            comment_data.comment_text, 
            current_time_str
        )
        
        if new_comment_id is None:
            raise Exception("コメントのDB保存に失敗しました。")

    except Exception as e:
        # 500 サーバー内部エラー処理
        print(f"Server Error during comment creation: {e}")
        error_message = "コメント作成中にサーバーエラーが発生しました。"
        if "PostgreSQL connection error" in str(e):
             error_message = "PostgreSQLへの接続/操作に失敗しました。DB設定を確認してください。"
             
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=ErrorResponse(error_code="50001", message=error_message).model_dump(),
        )
    finally:
        # 4. DB接続を必ず閉じる
        if conn:
            conn.close()
    
    # 成功時のレスポンスを返す (status_code=200)
    return SuccessResponse(
        message="コメントを作成しました。",
        comment=CommentDetailResponse(
            comment_id=new_comment_id, 
            post_id=post_id,
            comment_text=comment_data.comment_text,
            user=mock_user_info,
            created_at=current_time_dt.replace(microsecond=0)
        )
    )