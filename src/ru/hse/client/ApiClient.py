import requests
from ping3 import ping as icmp_ping

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse as Response


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str):
        self.connection_uri = url.rstrip("/")

    def _post(self, path: str, **fields: str | int | float) -> Response:
        try:
            result = requests.post(
                self.connection_uri + path, json=fields, timeout=(3.05, 10)
            )
            result.raise_for_status()
            return Response.from_string(result.text)
        except (requests.ConnectionError, requests.Timeout) as exc:
            return Response(Response.CONNECTION_ERROR, str(exc))
        except requests.RequestException as exc:
            return Response(Response.UNDEFINED_ERROR, str(exc))

    def withdraw(self, login: str, session: int, balance: float) -> Response:
        return self._post(
            "/account/withdraw", login=login, session=session, amount=balance
        )

    def deposit(self, login: str, session: int, balance: float) -> Response:
        return self._post(
            "/account/deposit", login=login, session=session, amount=balance
        )

    def get_balance(self, login: str, session: int) -> Response:
        return self._post("/account/balance", login=login, session=session)

    def register(self, login: str, password: str) -> Response:
        return self._post("/register", login=login, password=password)

    def login(self, login: str, password: str) -> Response:
        return self._post("/login", login=login, password=password)

    def logout(self, login: str, active_session: int) -> Response:
        return self._post("/account/logout", login=login, session=active_session)

    def ping(self, host: str, retry_count: int) -> bool:
        for _ in range(1 + max(0, retry_count)):
            try:
                delay = icmp_ping(host, timeout=2)
            except OSError:
                continue
            if delay is not None and delay is not False:
                return True
        return False
