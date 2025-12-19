from fastapi import FastAPI, Depends, HTTPException, status, Query
from redis.asyncio import Redis

from .config import settings
from .deps import get_redis, init_redis, close_redis
from .schemas import PhoneAddressCreate, AddressUpdate, PhoneAddressOut

app = FastAPI(title=settings.app_name)


@app.on_event("startup")
async def on_startup():
    await init_redis()


@app.on_event("shutdown")
async def on_shutdown():
    await close_redis()


@app.get("/health")
async def health(redis: Redis = Depends(get_redis)):
    try:
        pong = await redis.ping()
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"redis unavailable: {e}")
    return {"status": "ok", "redis": pong}


@app.get("/phones/{phone}", response_model=PhoneAddressOut)
async def get_address(phone: str, redis: Redis = Depends(get_redis)):
    address = await redis.get(phone)
    if address is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="phone not found")
    return PhoneAddressOut(phone=phone, address=address)


@app.post(
    "/phones",
    response_model=PhoneAddressOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_mapping(
    payload: PhoneAddressCreate,
    overwrite: bool = Query(False, description="Если true, то перезаписывать при конфликте"),
    redis: Redis = Depends(get_redis),
):
    if overwrite:
        await redis.set(payload.phone, payload.address)
        return PhoneAddressOut(phone=payload.phone, address=payload.address)

    # Атомарное создание: SET key value NX
    created = await redis.set(payload.phone, payload.address, nx=True)
    if not created:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="phone already exists")
    return PhoneAddressOut(phone=payload.phone, address=payload.address)


@app.put("/phones/{phone}", response_model=PhoneAddressOut)
async def update_mapping(phone: str, payload: AddressUpdate, redis: Redis = Depends(get_redis)):
    exists = await redis.exists(phone)
    if not exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="phone not found")

    await redis.set(phone, payload.address)
    return PhoneAddressOut(phone=phone, address=payload.address)


@app.delete("/phones/{phone}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_mapping(phone: str, redis: Redis = Depends(get_redis)):
    deleted = await redis.delete(phone)
    if deleted == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="phone not found")
    return None
