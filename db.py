import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2 import Error
from typing import Optional, List, Dict, Any

# --- PostgreSQL 接続設定 ---
DB_NAME = "fastapi_comment_db"
DB_USER = "postgres"
DB_PASS = "your_db_password" # ★ あなたのパスワードに変更してください ★
DB_HOST = "localhost"
DB_PORT = "5432"

def create_connection() -> Optional[psycopg2.extensions.connection]:
    """PostgreSQLデータベースへの接続を作成する"""
    conn = None
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=DB_PASS,
            host=DB_HOST,
            port=DB_PORT
        )
        return conn
    except Error as e:
        print(f"PostgreSQL connection error: {e}")
        return None

def initialize_db(conn: psycopg2.extensions.connection):
    """コメントテーブルとユーザーテーブルを作成し、ユーザーデータを投入する"""
    sql_create_users_table = """ 
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            user_name TEXT NOT NULL,
            user_handle TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        ); 
    """
    sql_create_comments_table = """ 
        CREATE TABLE IF NOT EXISTS comments (
            comment_id SERIAL PRIMARY KEY,
            post_id INTEGER NOT NULL,
            user_id INTEGER REFERENCES users(user_id) ON DELETE CASCADE,
            comment_text TEXT NOT NULL,
            created_at TIMESTAMP WITHOUT TIME ZONE NOT NULL
        ); 
    """
    
    # テスト用ユーザーデータ（JWTで使ったIDに合わせています）
    user_data = (4567, '田中 太郎', 'tanaka001', 'tanaka@example.com')
    sql_insert_user = """
        INSERT INTO users (user_id, user_name, user_handle, email) 
        VALUES (%s, %s, %s, %s) 
        ON CONFLICT (user_id) DO NOTHING;
    """
    
    try:
        with conn.cursor() as cursor:
            # 1. テーブル作成
            cursor.execute(sql_create_users_table)
            cursor.execute(sql_create_comments_table)
            # 2. テストユーザー挿入（既に存在する場合はスキップ）
            cursor.execute(sql_insert_user, user_data)
        conn.commit()
        print("INFO: Database tables and test user data initialized successfully.")
    except Error as e:
        print(f"Error initializing PostgreSQL database: {e}")

def save_comment(conn: psycopg2.extensions.connection, post_id: int, user_id: int, comment_text: str, created_at: str) -> Optional[int]:
    """コメントをDBに挿入し、DB生成IDを返す"""
    sql_insert_comment = """ 
        INSERT INTO comments(post_id, user_id, comment_text, created_at)
        VALUES(%s, %s, %s, %s) 
        RETURNING comment_id;
    """
    new_id = None
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql_insert_comment, (post_id, user_id, comment_text, created_at))
            new_id = cursor.fetchone()[0]
        conn.commit()
        return new_id
    except Error as e:
        print(f"Error saving comment to PostgreSQL: {e}")
        conn.rollback() 
        return None

def get_user_info_by_id(conn: psycopg2.extensions.connection, user_id: int) -> Optional[Dict[str, Any]]:
    """ユーザーIDに基づいてユーザー名とハンドルを取得する"""
    sql_select_user = "SELECT user_id, user_name, user_handle FROM users WHERE user_id = %s;"
    try:
        # RealDictCursorを使用して、結果を辞書形式で取得
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(sql_select_user, (user_id,))
            result = cursor.fetchone()
            return result
    except Error as e:
        print(f"Error fetching user info from PostgreSQL: {e}")
        return None