from pydantic import BaseModel, EmailStr, field_validator, model_validator
from typing import Optional, List
from datetime import datetime

class OTPRequest(BaseModel):
    email: Optional[EmailStr] = None
    mobile: Optional[str] = None

    @model_validator(mode="after")
    def check_one_identifier(self):
        if not self.email and not self.mobile:
            raise ValueError("Provide either email or mobile")
        if self.email and self.mobile:
            raise ValueError("Provide only one of email or mobile")
        return self

    @field_validator("mobile")
    @classmethod
    def validate_mobile(cls, v):
        if v is None:
            return v
        digits = "".join([ch for ch in v if ch.isdigit()])
        if len(digits) < 8 or len(digits) > 15:
            raise ValueError("Mobile must be 8-15 digits")
        return digits

class OTPVerify(OTPRequest):
    otp: str

    @field_validator("otp")
    @classmethod
    def validate_otp(cls, v):
        if not (len(v) == 6 and v.isdigit()):
            raise ValueError("OTP must be 6 digits")
        return v

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds until access token expiry

class BookBase(BaseModel):
    title: str
    author: str
    published_year: Optional[int] = None
    price: Optional[float] = None

class BookCreate(BookBase):
    pass

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    published_year: Optional[int] = None
    price: Optional[float] = None

class BookOut(BookBase):
    id: int

    class Config:
        from_attributes = True

class UserOut(BaseModel):
    id: int
    email: Optional[EmailStr] = None
    mobile_number: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
