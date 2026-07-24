from fastapi import HTTPException, APIRouter, Depends, status
from passlib.context import CryptContext
from jose import jwt
from sqlalchemy.ext.asyncio import AsyncSession
from config import config
from database.models import User, UserRefresh
from database.schemas import UserInputSchema, UserRefreshSchema, UserLoginSchema
import uuid
from sqlalchemy import select, delete
from database.connection import get_db
from datetime import datetime, timezone, timedelta

router = APIRouter(prefix='/auth', tags=['Authorization'])

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def create_token(data: dict, expires_delta: timedelta) -> str:
    to_encode = data.copy()
    expiration_time = datetime.now(timezone.utc) + expires_delta
    to_encode.update({'exp': expiration_time, 'jti': str(uuid.uuid4())})
    return jwt.encode(to_encode, config.SECRET_KEY, algorithm=config.ALGORITHM)

def create_access_token(user: User) -> str:
    return create_token({
        'sub': str(user.id),
        'user_id': user.id,
        'username': user.username,
        'status': user.status,
        'token_type': 'access'
    }, expires_delta=timedelta(minutes=config.ACCESS_TOKEN_LIFETIME))

def create_refresh_token(user: User) -> str:
    return create_token({
        'sub': str(user.id),
        'token_type': 'refresh'
    }, expires_delta=timedelta(days=config.REFRESH_TOKEN_LIFETIME))

@router.post('/register', response_model=dict, tags=['Authorization'])
async def register(schema: UserInputSchema, db: AsyncSession = Depends(get_db)):
    username_res = await db.execute(select(User).where(User.username==schema.username))
    username_scal = username_res.scalar_one_or_none()

    if username_scal:
        raise HTTPException(detail='This username is already taken', status_code=status.HTTP_409_CONFLICT)

    if schema.email:
        email_res = await db.execute(select(User).where(User.email==schema.email))
        email_scal = email_res.scalar_one_or_none()
        if email_scal:
            raise HTTPException(detail='This email is already taken', status_code=status.HTTP_409_CONFLICT)

    if schema.phone:
        phone_res = await db.execute(select(User).where(User.phone==schema.phone))
        phone_scal = phone_res.scalar_one_or_none()
        if phone_scal:
            raise HTTPException(detail='This phone number is already in use', status_code=status.HTTP_409_CONFLICT)

    update_data = schema.model_dump()
    update_data['password'] = hash_password(schema.password)
    user = User(**update_data)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return {
        'detail': 'Successfully registered in'
    }

@router.post('/login', response_model=dict, tags=['Authorization'])
async def login(schema: UserLoginSchema, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(User).where(User.username==schema.username))
    scalar = result.scalar_one_or_none()

    if not scalar or not verify_password(schema.password, scalar.password):
        raise HTTPException(detail='Invalid credentials', status_code=status.HTTP_401_UNAUTHORIZED)

    access_token = create_access_token(scalar)
    refresh_token = create_refresh_token(scalar)
    refresh = UserRefresh(user_id=scalar.id, token=refresh_token)

    db.add(refresh)
    await db.commit()
    await db.refresh(refresh)
    return {
        'detail': 'Successfully logged in',
        'access': access_token,
        'refresh': refresh_token,
        'token-type': 'Bearer'
    }

@router.post('/logout', response_model=dict, tags=['Authorization'])
async def logout(schema: UserRefreshSchema, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserRefresh).where(UserRefresh.token==schema.refresh_token))
    scalar = result.scalar_one_or_none()

    if not scalar:
        raise HTTPException(detail='Invalid or expired token', status_code=status.HTTP_401_UNAUTHORIZED)

    await db.execute(delete(UserRefresh).where(UserRefresh.user_id==scalar.user_id))
    await db.commit()
    return {
        'detail': 'Successfully logged out'
    }

@router.post('/access', response_model=dict, tags=['Authorization'])
async def access(schema: UserRefreshSchema, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserRefresh).where(UserRefresh.token==schema.refresh_token))
    scalar = result.scalar_one_or_none()

    if not scalar:
        raise HTTPException(detail='Invalid or expired token', status_code=status.HTTP_401_UNAUTHORIZED)

    user_query = select(User).where(User.id == scalar.user_id)
    user_res = await db.execute(user_query)
    user = user_res.scalar_one_or_none()

    access_token = create_access_token(user)
    return {
        'access': access_token,
        'token-type': 'Bearer'
    }