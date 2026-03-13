import sys
import os
import threading
from typing import Dict, List, Any

# Simple mock for testing on non-Windows
class MockSKCenterLib:
    def SKCenterLib_SetAuthority(self, nAuthorityFlag: int) -> int:
        return 0
    def SKCenterLib_Login(self, user_id: str, password: str) -> int:
        if user_id == "test" and password == "test":
            return 0
        return 1001
    def SKCenterLib_GetReturnCodeMessage(self, code: int) -> str:
        if code == 0:
            return "Success"
        return "Error"
    def SKCenterLib_SetLogPath(self, path: str) -> int:
        return 0

class MockSKOrderLib:
    def SKOrderLib_Initialize(self) -> int:
        return 0
    def GetUserAccount(self) -> int:
        return 0
    def SendStockProxyOrder(self, user_id, stock_no, full_account, price, order_type, special_trade_type, trade_type, period, qty, price_mark, msg_buf) -> int:
        return 0
    def UnlockOrder(self, market_type: int) -> int:
        return 0

class MockSKQuoteLib:
    def SKQuoteLib_EnterMonitorLONG(self) -> int:
        return 0
    def SKQuoteLib_RequestStocks(self, page: int, stock_nos: str) -> int:
        return 0

class CapitalAPIWrapper:
    def __init__(self, mock_mode: bool = False):
        self.mock_mode = mock_mode
        self.sk_center = None
        self.sk_order = None
        self.sk_quote = None
        self.sk_reply = None
        self.is_initialized = False
        
        # Accounts data
        self.user_accounts: Dict[str, List[str]] = {}
        # Real-time quotes cache
        self.quotes: Dict[str, Dict[str, Any]] = {}

        if not self.mock_mode and sys.platform == 'win32':
            try:
                import comtypes.client
                # Try to load module
                try:
                    comtypes.client.GetModule(r'SKCOM.dll')
                    import comtypes.gen.SKCOMLib as sk
                    self.sk_center = comtypes.client.CreateObject(sk.SKCenterLib, interface=sk.ISKCenterLib)
                    self.sk_order = comtypes.client.CreateObject(sk.SKOrderLib, interface=sk.ISKOrderLib)
                    self.sk_quote = comtypes.client.CreateObject(sk.SKQuoteLib, interface=sk.ISKQuoteLib)
                    self.sk_reply = comtypes.client.CreateObject(sk.SKReplyLib, interface=sk.ISKReplyLib)
                    self.is_initialized = True
                    self._setup_events()
                except Exception as e:
                    print(f"Failed to load SKCOM.dll: {e}. Falling back to mock mode.")
                    self.mock_mode = True
            except ImportError:
                print("comtypes not installed. Falling back to mock mode.")
                self.mock_mode = True
        else:
            self.mock_mode = True
            
        if self.mock_mode:
            self.sk_center = MockSKCenterLib()
            self.sk_order = MockSKOrderLib()
            self.sk_quote = MockSKQuoteLib()
            self.sk_reply = None
            self.is_initialized = True

    def _setup_events(self):
        class SKQuoteLibEvent:
            def __init__(self, wrapper):
                self.wrapper = wrapper

            def OnNotifyQuoteLONG(self, sMarketNo, nIndex):
                import comtypes.gen.SKCOMLib as sk
                pSKStock = sk.SKSTOCKLONG()
                # GetStockByIndexLONG populates pSKStock
                pSKStock, nCode = self.wrapper.sk_quote.SKQuoteLib_GetStockByIndexLONG(sMarketNo, nIndex, pSKStock)
                
                stock_no = pSKStock.bstrStockNo
                if stock_no:
                    # nClose normally has 2 decimal point scale e.g. 1000 = 10.00
                    price = pSKStock.nClose / 100.0
                    self.wrapper.quotes[stock_no] = {
                        "stock_no": stock_no,
                        "name": pSKStock.bstrStockName,
                        "price": price,
                        "qty": pSKStock.nTQty,
                        "open": pSKStock.nOpen / 100.0,
                        "high": pSKStock.nHigh / 100.0,
                        "low": pSKStock.nLow / 100.0,
                    }
                    
            def OnNotifyTicksLONG(self, sMarketNo, nIndex, nPtr, nDate, nTimehms, nTimemillismicros, nBid, nAsk, nClose, nQty, nSimulate):
                # We could pull tick streams here as requested
                pass
                
        if not self.mock_mode and sys.platform == 'win32':
            import comtypes.client
            self.quote_event_handler = SKQuoteLibEvent(self)
            self.quote_connection = comtypes.client.GetEvents(self.sk_quote, self.quote_event_handler)

    def get_message(self, code: int) -> str:
        if self.sk_center:
            try:
                return self.sk_center.SKCenterLib_GetReturnCodeMessage(code)
            except Exception:
                return f"Unknown Code {code}"
        return ""

    def login(self, user_id: str, password: str, authority_flag: int = 0) -> int:
        if not self.sk_center:
            return -1
        
        # Set Authority
        if hasattr(self.sk_center, 'SKCenterLib_SetAuthority'):
            self.sk_center.SKCenterLib_SetAuthority(authority_flag)
            
        # Call Login
        code = self.sk_center.SKCenterLib_Login(user_id, password)
        if code == 0 and not self.mock_mode:
            # Initialize Order Lib on successful login
            try:
                self.sk_order.SKOrderLib_Initialize()
                self.sk_order.GetUserAccount()
            except Exception:
                pass
        return code

    def enter_monitor(self) -> int:
        if not self.sk_quote:
            return -1
        # Call EnterMonitorLONG
        if hasattr(self.sk_quote, 'SKQuoteLib_EnterMonitorLONG'):
            return self.sk_quote.SKQuoteLib_EnterMonitorLONG()
        return -1
        
    def request_stock(self, page: int, stock_no: str) -> int:
        if not self.sk_quote:
            return -1
        # Subscription: "TS,1101"
        target_str = stock_no
        # In mock mode, we just inject fake data
        if self.mock_mode:
            self.quotes[stock_no] = {
                "stock_no": stock_no,
                "price": 100.5,
                "qty": 42
            }
        if hasattr(self.sk_quote, 'SKQuoteLib_RequestStocks'):
            return self.sk_quote.SKQuoteLib_RequestStocks(page, target_str)
        return -1

    def get_quote(self, stock_no: str) -> Dict[str, Any]:
        return self.quotes.get(stock_no, {})

api_wrapper = CapitalAPIWrapper(mock_mode=(sys.platform != 'win32'))
