from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID

# --- ユーザー情報のネストされたスキーマ ---
# レスポンス成功時 (user_masterテーブルから取得する情報)
class UserInCommentResponse(BaseModel):
    """コメントレスポンスに含まれるユーザー情報"""
    user_id: int = Field(..., example=123)
    user_name: str = Field(..., example="山田 太郎")
    user_handle: str = Field(..., example="yamada001")


# --- コメント情報のネストされたスキーマ ---
# レスポンス成功時
class CommentDetailResponse(BaseModel):
    """コメント単体の詳細情報"""
    comment_id: int = Field(..., example=1)
    post_id: int = Field(..., example=10) # パスパラメータから取得
    comment_text: str = Field(..., example="とても良い投稿ですね！")
    # user_masterテーブルから取得した情報
    user: UserInCommentResponse 
    created_at: datetime = Field(..., example=datetime(2025, 1, 15, 10, 0, 0))


# --- リクエストボディのスキーマ ---
class CommentCreateRequest(BaseModel):
    """コメント作成リクエストボディのスキーマ"""
    # 仕様書の「リクエストボディ」の表に合わせてcomment_textを使用
    comment_text: str = Field(..., max_length=500, description="コメント本文（1〜500文字）")


# --- レスポンスボディのトップレベルスキーマ (成功時: 200/201) ---
class SuccessResponse(BaseModel):
    """成功時の標準レスポンス構造"""
    message: str = Field(..., example="コメントを作成しました。")
    comment: CommentDetailResponse # ネストされたコメント情報

# --- エラーレスポンスのスキーマ (400, 401, 500) ---
class ErrorResponse(BaseModel):
    error_code: str
    message: str