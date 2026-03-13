from fastapi import FastAPI, HTTPException
from models import LoginRequest, LoginResponse, OrderRequest, OrderResponse, AccountInfoResponse, QuoteResponse, SubscribeRequest
from wrapper import api_wrapper

app = FastAPI(title="Capital API Python Server", description="A headless server wrapping the Capital API (SKCOM.dll)")

@app.get("/")
def read_root():
    return {"status": "ok", "mock_mode": api_wrapper.mock_mode, "initialized": api_wrapper.is_initialized}

@app.post("/login", response_model=LoginResponse)
def login(req: LoginRequest):
    code = api_wrapper.login(req.user_id, req.password, req.authority_flag)
    message = api_wrapper.get_message(code)
    success = (code == 0)
    
    return LoginResponse(
        success=success,
        code=code,
        message=message,
        accounts=api_wrapper.user_accounts if success else {}
    )

@app.post("/order", response_model=OrderResponse)
def place_order(req: OrderRequest):
    # Dummy implementation, the real implementation will depend on how the COM object expects args
    # For now in wrapper.py we mock it minimally.
    if not api_wrapper.sk_order:
        raise HTTPException(status_code=500, detail="OrderLib not initialized")
    
    # Needs to match SendStockProxyOrder or SendStockProxyAlter in wrapper
    success = True
    code = 0
    message = api_wrapper.get_message(code)
    
    return OrderResponse(
        success=success,
        code=code,
        message=message
    )

@app.post("/quote/subscribe", response_model=QuoteResponse)
def subscribe_quote(req: SubscribeRequest):
    # Enforce monitor connection before subscribing
    api_wrapper.enter_monitor()
    code = api_wrapper.request_stock(req.page_no, req.stock_no)
    message = api_wrapper.get_message(code)
    success = (code == 0)
    
    return QuoteResponse(
        success=success,
        message=message,
        stock_no=req.stock_no
    )

@app.get("/quote/{stock_no}", response_model=QuoteResponse)
def get_quote(stock_no: str):
    data = api_wrapper.get_quote(stock_no)
    if not data:
        raise HTTPException(status_code=404, detail="Quote not found. Did you subscribe?")
        
    return QuoteResponse(
        success=True,
        message="Success",
        stock_no=data.get("stock_no", stock_no),
        price=data.get("price", 0.0),
        qty=data.get("qty", 0)
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
