# models.py
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
# from flask_sqlalchemy import SQLAlchemy


Base = declarative_base()
#创建db对象
# db=SQLAlchemy(model_class=Base)

# 定义测试结果表
class CaseResult(Base):
    __tablename__ = 'test_case_results'

    id = Column(Integer, primary_key=True, autoincrement=True)
    case_id = Column(String(50), nullable=False)
    title = Column(String(200))
    run_time = Column(DateTime, default=datetime.now)
    actual_light = Column(String(50))
    actual_version = Column(String(50))
    is_passed = Column(Boolean, default=False)
    error_message = Column(String(500), nullable=True)

# 初始化数据库连接 (在本地生成一个 bell_test.db 文件)
 # MySQL 示例
engine = create_engine(
    'mysql+pymysql://root:123456@localhost:3306/bell_test',
    echo=False
)

Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)