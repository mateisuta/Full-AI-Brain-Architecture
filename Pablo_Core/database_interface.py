import os
from typing import Dict, Any, Optional, List
from passlib.context import CryptContext
from sqlalchemy import create_engine, MetaData, Table, Column, Integer, String, Float, select, update, insert
from sqlalchemy.exc import IntegrityError

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

metadata = MetaData()

users_table = Table(
    'users', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('email', String(255), unique=True, nullable=False),
    Column('password_hash', String(255), nullable=False),
    Column('balance', Float, default=1.0),
    Column('name', String(255))
)

ip_tracking_table = Table(
    'ip_tracking', metadata,
    Column('ip_address', String(255), primary_key=True),
    Column('spent', Float, default=0.0)
)

workspaces_table = Table(
    'workspaces', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('user_id', String(255), nullable=False),
    Column('name', String(255), nullable=False),
    Column('created_at', Float, nullable=False),
    Column('storage_type', String(50), default='gcs'),
    Column('storage_limit_mb', Float, nullable=True),
    Column('storage_used_mb', Float, default=0.0),
    Column('gdrive_folder_id', String(255), nullable=True)
)

projects_table = Table(
    'projects', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('user_id', String(255), nullable=False),
    Column('name', String(255), nullable=False),
    Column('created_at', Float, nullable=False),
    Column('workspace_id', Integer, nullable=True)
)

chat_history_table = Table(
    'chat_history', metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('user_id', String(255), nullable=False),
    Column('role', String(50), nullable=False),
    Column('content', String, nullable=False),
    Column('timestamp', Float, nullable=False),
    Column('project_id', Integer, nullable=True),
    Column('session_id', String(255), nullable=True)
)

class DatabaseInterface:
    def __init__(self):
        self.db_url = os.getenv("DATABASE_URL")
        
        if not self.db_url:
            self.base_dir = os.path.dirname(os.path.abspath(__file__))
            if os.getenv("K_SERVICE"):
                self.db_path = "/tmp/auth_db.sqlite"
            else:
                self.db_path = os.path.join(self.base_dir, "auth_db.sqlite")
            self.db_url = f"sqlite:///{self.db_path}"
        
        try:
            if self.db_url:
                # Fix driver string
                self.db_url = self.db_url.replace("postgres://", "postgresql+pg8000://", 1)
                self.db_url = self.db_url.replace("postgresql://", "postgresql+pg8000://", 1)
                # Fix logical database name
                self.db_url = self.db_url.replace("@/pablo-database?", "@/postgres?")
                
            self.engine = create_engine(self.db_url, pool_pre_ping=True, pool_recycle=300)
            
            # Test the connection immediately to catch offline proxies
            with self.engine.connect() as conn:
                pass
                
            self._init_db()
        except Exception as e:
            print(f"⚠️ [DATABASE WARNING] Could not connect to primary PostgreSQL database (Proxy likely offline).")
            print(f"⚠️ Falling back to local SQLite to keep Pablo online. Error: {e}")
            
            # Graceful Fallback
            self.base_dir = os.path.dirname(os.path.abspath(__file__))
            self.db_path = os.path.join(self.base_dir, "auth_db.sqlite")
            self.db_url = f"sqlite:///{self.db_path}"
            self.engine = create_engine(self.db_url, pool_pre_ping=True, pool_recycle=300)
            self._init_db()

    def _init_db(self):
        try:
            metadata.create_all(self.engine)
            print("[DB] Connection successful, tables verified.")
        except Exception as e:
            print(f"[DB ERROR] Could not initialize database: {e}")
            # Do not exit, allow FastAPI to boot so it doesn't return 503

    def register_user(self, email: str, password: str, name: str) -> bool:
        with self.engine.begin() as conn:
            try:
                hashed = pwd_context.hash(password)
                stmt = insert(users_table).values(email=email, password_hash=hashed, name=name, balance=1.0)
                conn.execute(stmt)
                return True
            except IntegrityError:
                return False  # Email already exists

    def authenticate_user(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        with self.engine.connect() as conn:
            stmt = select(users_table).where(users_table.c.email == email)
            row = conn.execute(stmt).fetchone()
            
            if row and pwd_context.verify(password, row.password_hash):
                return {
                    "id": row.id,
                    "email": row.email,
                    "balance": row.balance,
                    "name": row.name
                }
            return None

    def update_ip_usage(self, ip_address: str, cost: float) -> float:
        with self.engine.begin() as conn:
            # Check if exists
            stmt = select(ip_tracking_table.c.spent).where(ip_tracking_table.c.ip_address == ip_address)
            row = conn.execute(stmt).fetchone()
            
            if row:
                new_spent = row.spent + cost
                upd_stmt = update(ip_tracking_table).where(ip_tracking_table.c.ip_address == ip_address).values(spent=new_spent)
                conn.execute(upd_stmt)
            else:
                new_spent = cost
                ins_stmt = insert(ip_tracking_table).values(ip_address=ip_address, spent=cost)
                conn.execute(ins_stmt)
                
            return new_spent

    def get_user_wallet(self, user_id: str) -> Dict[str, Any]:
        with self.engine.connect() as conn:
            stmt = select(users_table.c.balance).where(users_table.c.email == user_id)
            row = conn.execute(stmt).fetchone()
            if row:
                return {"balance": row.balance}
            return {}

    def save_chat_message(self, user_id: str, role: str, content: str, project_id: Optional[int] = None, session_id: Optional[str] = None):
        import time
        with self.engine.begin() as conn:
            stmt = insert(chat_history_table).values(
                user_id=user_id,
                role=role,
                content=content,
                timestamp=time.time(),
                project_id=project_id,
                session_id=session_id
            )
            conn.execute(stmt)

    def get_chat_history(self, user_id: str, session_id: Optional[str] = None, project_id: Optional[int] = None):
        with self.engine.connect() as conn:
            stmt = select(chat_history_table).where(chat_history_table.c.user_id == user_id)
            if session_id:
                stmt = stmt.where(chat_history_table.c.session_id == session_id)
            if project_id:
                stmt = stmt.where(chat_history_table.c.project_id == project_id)
            stmt = stmt.order_by(chat_history_table.c.timestamp)
            rows = conn.execute(stmt).fetchall()
            history = []
            for row in rows:
                history.append({
                    "id": str(row.id),
                    "role": row.role,
                    "content": row.content,
                    "timestamp": row.timestamp,
                    "project_id": row.project_id,
                    "session_id": row.session_id
                })
            return history

    def update_user_wallet(self, user_id: str, data: Dict[str, Any]):
        balance = data.get("balance")
        if balance is not None:
            with self.engine.begin() as conn:
                stmt = update(users_table).where(users_table.c.email == user_id).values(balance=balance)
                conn.execute(stmt)

    def create_workspace(self, user_id: str, name: str, storage_type: str = 'gcs', storage_limit_mb: Optional[float] = None, gdrive_folder_id: Optional[str] = None) -> Dict[str, Any]:
        import time
        with self.engine.begin() as conn:
            stmt = insert(workspaces_table).values(
                user_id=user_id,
                name=name,
                created_at=time.time(),
                storage_type=storage_type,
                storage_limit_mb=storage_limit_mb,
                storage_used_mb=0.0,
                gdrive_folder_id=gdrive_folder_id
            )
            result = conn.execute(stmt)
            return {"id": result.inserted_primary_key[0], "user_id": user_id, "name": name, "storage_type": storage_type, "storage_limit_mb": storage_limit_mb}

    def get_workspaces(self, user_id: str) -> List[Dict[str, Any]]:
        with self.engine.connect() as conn:
            stmt = select(workspaces_table).where(workspaces_table.c.user_id == user_id).order_by(workspaces_table.c.created_at)
            rows = conn.execute(stmt).fetchall()
            return [{
                "id": row.id, "user_id": row.user_id, "name": row.name, "created_at": row.created_at,
                "storage_type": row.storage_type, "storage_limit_mb": row.storage_limit_mb,
                "storage_used_mb": row.storage_used_mb, "gdrive_folder_id": row.gdrive_folder_id
            } for row in rows]

    def create_project(self, user_id: str, name: str, workspace_id: Optional[int] = None) -> Dict[str, Any]:
        import time
        with self.engine.begin() as conn:
            stmt = insert(projects_table).values(
                user_id=user_id,
                name=name,
                created_at=time.time(),
                workspace_id=workspace_id
            )
            result = conn.execute(stmt)
            return {"id": result.inserted_primary_key[0], "user_id": user_id, "name": name, "workspace_id": workspace_id}

    def get_projects(self, user_id: str, workspace_id: Optional[int] = None) -> List[Dict[str, Any]]:
        with self.engine.connect() as conn:
            stmt = select(projects_table).where(projects_table.c.user_id == user_id)
            if workspace_id is not None:
                stmt = stmt.where(projects_table.c.workspace_id == workspace_id)
            stmt = stmt.order_by(projects_table.c.created_at)
            rows = conn.execute(stmt).fetchall()
            return [{"id": row.id, "user_id": row.user_id, "name": row.name, "created_at": row.created_at, "workspace_id": row.workspace_id} for row in rows]

    def move_chat_to_project(self, chat_id: int, project_id: int) -> bool:
        with self.engine.connect() as conn:
            stmt = update(chat_history_table).where(chat_history_table.c.id == chat_id).values(project_id=project_id)
            result = conn.execute(stmt)
            conn.commit()
            return result.rowcount > 0

    def get_unorganized_sessions(self, user_id: str):
        with self.engine.connect() as conn:
            # Get distinct session_ids where project_id is null
            stmt = select(chat_history_table.c.session_id).where(
                chat_history_table.c.user_id == user_id,
                chat_history_table.c.project_id.is_(None),
                chat_history_table.c.session_id.is_not(None)
            ).distinct()
            result = conn.execute(stmt)
            return [{"session_id": row[0]} for row in result]

    def assign_session_to_project(self, user_id: str, session_id: str, project_id: int):
        with self.engine.connect() as conn:
            stmt = update(chat_history_table).where(
                chat_history_table.c.user_id == user_id,
                chat_history_table.c.session_id == session_id
            ).values(project_id=project_id)
            conn.execute(stmt)
            conn.commit()

    def delete_session(self, user_id: str, session_id: str):
        from sqlalchemy import delete
        with self.engine.connect() as conn:
            stmt = delete(chat_history_table).where(
                chat_history_table.c.user_id == user_id,
                chat_history_table.c.session_id == session_id
            )
            conn.execute(stmt)
            conn.commit()

db_client = DatabaseInterface()
