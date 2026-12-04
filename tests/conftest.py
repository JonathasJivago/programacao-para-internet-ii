import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.main import app
from app.models import Usuario, table_registry
from database import get_session
from security import get_password_hash
import pytest_asyncio
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession
)


@pytest.fixture
def client(session):
    def get_session_override():
        return session

    with TestClient(app) as client:
        app.dependency_overrides[get_session] = get_session_override
        yield client

    app.dependency_overrides.clear()


@pytest_asyncio.fixture
async def session():
    engine = create_async_engine(
        'sqlite+aiosqlite:///:memory:',
        connect_args={'check_same_thread': False},
        poolclass=StaticPool,
    )

    async with engine.begin() as conn: 
        await conn.run_sync(table_registry.metadata.create_all) 

    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(table_registry.metadata.drop_all)


@pytest_asyncio.fixture
async def usuario(session):
    senha_em_texto = '12345'
    usuario = Usuario(
        nome='Bob',
        email='bob@example.com',
        senha=get_password_hash(senha_em_texto),
    )
    session.add(usuario)
    await session.commit()
    await session.refresh(usuario)
    usuario.senha_em_texto = senha_em_texto
    return usuario

@pytest_asyncio.fixture
async def usuario2(session):
    senha_em_texto = '12345'
    usuario = Usuario(
        nome='Clara',
        email='clara@example.com',
        senha=get_password_hash(senha_em_texto),
    )
    session.add(usuario)
    await session.commit()
    await session.refresh(usuario)
    usuario.senha_em_texto = senha_em_texto
    return usuario

@pytest.fixture
def lista(session):
    lista = []
    usuario = Usuario(nome='Bob', email='bob@example.com', senha='12345')
    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    lista.append(usuario)

    usuario = Usuario(nome='Carol', email='carol@example.com', senha='12345')
    session.add(usuario)
    session.commit()
    session.refresh(usuario)
    lista.append(usuario)

    return lista


@pytest_asyncio.fixture
async def token(client, usuario):
    response = client.post(
        '/auth/token',
        data={'username': usuario.email, 'password': usuario.senha_em_texto},
    )

    return response.json()['access_token']
