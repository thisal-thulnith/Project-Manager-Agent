from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import datetime

Base = declarative_base()

class Project(Base):
    __tablename__ = 'projects'

    project_id = Column(String, primary_key=True, autoincrement=False)
    assignee = Column(String, ForeignKey('users.user_id'), nullable=False)
    reporter = Column(String, ForeignKey('users.user_id'), nullable=False)
    description = Column(Text, nullable=False)
    created_by = Column(String, ForeignKey('users.user_id'), nullable=False)
    solution_document_path = Column(String(500), nullable=False)
    status = Column(String(50), nullable=False, default='active')
    created_at = Column(DateTime, default=datetime.datetime.now)
    project_name = Column(String(255), nullable=False)

    def to_dict(self):
        return {
            'project_id': self.project_id,
            'assignee': self.assignee,
            'reporter': self.reporter,
            'description': self.description,
            'created_by': self.created_by,
            'solution_document_path': self.solution_document_path,
            'status': self.status,
            'created_at': str(self.created_at) if self.created_at else None,
            'project_name': self.project_name
        }


# class User(Base):
#     __tablename__ = 'users'

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     user_email = Column(String(150), unique=True, nullable=False)
#     user_name = Column(String(255), unique=True, nullable=False)
#     user_role = Column(String(50), nullable=False, default='user')
#     created_at = Column(DateTime, default=datetime.datetime.utcnow)


class User(Base):
    __tablename__ = 'users'
    
    # Use the actual primary key from your table
    user_id = Column(String, primary_key=True)
    user_email = Column(String, primary_key=True)  # If email is your PK
    user_name = Column(String)
    user_role = Column(String)
    created_at = Column(DateTime)

    
    def __repr__(self):
        return f"<User(id = '{self.user_id}',email='{self.user_email}', name='{self.user_name}', role='{self.user_role}')>"
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'email': self.user_email,
            'name': self.user_name,
            'role': self.user_role,
            'created_at': str(self.created_at) if self.created_at else None
        }

class Document(Base):
    __tablename__ = 'documents'

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey('projects.id'), nullable=False)
    uploaded_by = Column(Integer, ForeignKey('users.id'), nullable=False)
    file_url = Column(String(500), nullable=False)
    doc_type = Column(String(100))
    created_at = Column(DateTime, default=datetime.datetime.now)
    
    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'uploaded_by': self.uploaded_by,
            'file_url': self.file_url,
            'doc_type': self.doc_type,
            'created_at': str(self.created_at) if self.created_at else None
        }

class StatusUpdate(Base):
    __tablename__ = 'status_updates'

    status_id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(String, nullable=False)
    user_id = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.now)

    def to_dict(self):
        return {
            'status_id': self.status_id,
            'project_id': self.project_id,
            'user_id': self.user_id,
            'content': self.content,
            'created_at': str(self.created_at) if self.created_at else None
        }