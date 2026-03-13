from pydantic import BaseModel
from typing import Optional, List, Dict, Any

class LoginRequest(BaseModel):
    user_id: str
    password: str
    authority_flag: int = 0  # 0: 正式, 1: 正式SGX, 2: 測試, 3: 測試SGX
    cert_id: Optional[str] = None
    log_path: Optional[str] = None

class LoginResponse(BaseModel):
    success: bool
    code: int
    message: str
    accounts: Dict[str, List[Any]] = {}

class OrderRequest(BaseModel):
    user_id: str
    stock_no: str
    full_account: str
    price: str
    order_type: str = "1"  # 1: limit, etc.
    special_trade_type: int = 0
    trade_type: int = 0
    period: int = 0
    qty: int
    price_mark: int = 0

class OrderResponse(BaseModel):
    success: bool
    code: int
    message: str

class AccountInfoResponse(BaseModel):
    success: bool
    code: int
    message: str
    broker_id: str = ""
    account_no: str = ""

class SubscribeRequest(BaseModel):
    stock_no: str
    page_no: int = 1

class QuoteResponse(BaseModel):
    success: bool
    message: str
    stock_no: str = ""
    price: float = 0.0
    qty: int = 0
    time: str = ""
