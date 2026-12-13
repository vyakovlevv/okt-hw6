import os
import time
import requests
import pytest
from subprocess import Popen, PIPE, TimeoutExpired
from pathlib import Path
from uuid import uuid4
from shutil import which

from ru.hse.client.Client import Client

LOCAL_URL = "http://127.0.0.1:7000"


def _wait_api(process: Popen, timeout_s: float = 30) -> None:
    # Jetty может открыть порт до регистрации маршрутов Javalin.
    deadline = time.monotonic() + timeout_s
    probe = {"login": uuid4().hex, "password": uuid4().hex}
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Java exited with code {process.returncode}")
        try:
            result = requests.post(f"{LOCAL_URL}/login", json=probe, timeout=1)
        except (requests.ConnectionError, requests.Timeout):
            time.sleep(0.2)
            continue
        if result.status_code == 200 and result.text.strip() == "3":
            return
        time.sleep(0.2)
    raise RuntimeError(f"Login API not ready within {timeout_s}s")


class TestServerClientSystem:
    @pytest.fixture(scope="module", autouse=True)
    def server_for_tests(self):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            yield "external-server"
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        java = which("java")
        if java is None:
            raise RuntimeError("Java is required for system tests")
        process = Popen(
            [java, "-jar", jar_path.name],
            cwd=str(server_dir),
            stdin=PIPE,
            text=True,
        )
        try:
            _wait_api(process)
            yield "local-server"
        finally:
            try:
                process.communicate("stop\n", timeout=5)
            except TimeoutExpired:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except TimeoutExpired:
                    process.kill()
                    process.wait()

    def setup_method(self):
        self.client = Client(os.getenv("SERVER_URL", LOCAL_URL), None)

    def test_client_register_success(self):
        # arrange
        rand_value = uuid4().hex[:12]
        login = f"loginRegisterCorrect_{rand_value}"

        # act
        account = self.client.register(login, "somePassword")

        # assert
        assert account is not None
        assert type(account.active_session) is int

        assert self.client.logout(account) is True

    def test_client_login_success(self):
        # arrange
        rand_value = uuid4().hex[:12]
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        assert self.client.logout(account) is True

        # act
        account = self.client.login(login, "somePassword")

        # assert
        assert account is not None
        assert type(account.active_session) is int

        assert self.client.logout(account) is True
