import base64
import json
from typing import Any, ClassVar

from javaobj import loads


class OperationResponse:
    # Константы кодов
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    CONNECTION_ERROR_RESPONSE: ClassVar["OperationResponse"]
    NOT_LOGGED_RESPONSE: ClassVar["OperationResponse"]
    INCORRECT_SESSION_RESPONSE: ClassVar["OperationResponse"]

    def __init__(self, code: int, body: Any = None):
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        sb = str(self.code)
        if self.body is not None:
            if isinstance(self.body, OperationResponse):
                sb += "|3|" + self.body.to_result_string()
            elif isinstance(self.body, str):
                sb += "|1|" + self.body
            else:
                sb += "|2|" + self._response_to_string(self.body)
        return sb

    @classmethod
    def from_string(cls, string: str) -> "OperationResponse":
        head, sep, remainder = string.partition("|")
        try:
            code = int(head)
            if not sep and code >= 0:
                return cls(code)
            mode, delim, body = remainder.partition("|")
            if delim:
                return cls(code, cls._decode_body(mode, body))
        except (ValueError, RuntimeError):
            return cls(cls.UNDEFINED_ERROR, string)
        return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
    def _decode_body(cls, mode: str, body: str) -> Any:
        if mode == "1":
            return body
        if mode == "2":
            return cls._response_from_string(body)
        if mode == "3":
            return cls.from_string(body)
        raise ValueError("Unknown response mode")

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        sb = self.code_to_error_message(self.code)
        if self.body is not None:
            sb += f"[{str(self.body)}]"
        return sb

    @staticmethod
    def _response_to_string(obj: Any) -> str:
        # Локальные числовые ответы храним как данные без исполняемого кода.
        try:
            data = json.dumps(obj, allow_nan=False).encode("utf-8")
        except (TypeError, ValueError) as exc:
            raise RuntimeError("Serialization error") from exc
        return base64.b64encode(data).decode("ascii")

    @staticmethod
    def _response_from_string(string: str) -> Any:
        data = base64.b64decode(string, validate=True)
        if data.startswith(b"\xac\xed\x00\x05"):
            # Java-сервер присылает числовую обёртку ObjectOutputStream.
            try:
                return loads(data).value
            except Exception as exc:
                raise RuntimeError("Invalid Java response") from exc
        return json.loads(data)


OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
