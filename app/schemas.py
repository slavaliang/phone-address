from pydantic import BaseModel, Field, constr

PhoneStr = constr(strip_whitespace=True, min_length=3, max_length=32)


class PhoneAddressCreate(BaseModel):
    phone: PhoneStr = Field(..., description="Номер телефона (ключ)")
    address: str = Field(..., min_length=1, max_length=2048, description="Адрес")


class AddressUpdate(BaseModel):
    address: str = Field(..., min_length=1, max_length=2048, description="Новый адрес")


class PhoneAddressOut(BaseModel):
    phone: str
    address: str
