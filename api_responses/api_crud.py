import aiohttp
from core import configs


BACKEND_API = configs.settings.BACKEND_URL


async def create_script(max_used: int = 50, status: str = "inactive") -> dict:
    """
      'http://127.0.0.1:8000/api/scripts/create?max_used=50&status=inactive' \
    :param max_used:
    :param status: active or inactive
    :return: dict - json response
    """
    async with aiohttp.ClientSession() as session:
        header = {"Auth": configs.settings.BACKEND_API_KEY}
        async with session.post(f"{BACKEND_API}/api/scripts/create?max_used={max_used}&status={status}", headers=header) as response:
            return await response.json()

async def create_testing_script(name: str, status: str = "active", max_used: int = 5):
    """
        'http://127.0.0.1:8000/api/scripts/create?max_used=50&status=inactive'
    :param name:
    :param status:
    :param max_used:
    :return:
    """
    header = {"Auth": configs.settings.BACKEND_API_KEY}
    async with aiohttp.ClientSession() as session:
        async with session.post(f"{BACKEND_API}/api/scripts/create?name={name}&max_used={max_used}&status={status}", headers=header) as response:
            return await response.json()

async def get_script(script_name: str) -> dict:
    """
      'http://127.0.0.1:8000/api/scripts/{name}/get' \
    :param script_name:
    :return:    {
                  "ok": true,
                  "error": null,
                  "data": {
                    "created_at": "2025-12-12T17:19:07.175362Z",
                    "updated_at": "2025-12-12T17:19:07.175433Z",
                    "id": 22,
                    "name": "Fby",
                    "status": "active",
                    "first_seen": null,
                    "max_used": 50,
                    "used": 0,
                    "fingerprint": null
                  }
                }
    """
    header = {"Auth": configs.settings.BACKEND_API_KEY}
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{BACKEND_API}/api/scripts/{script_name}/get", headers=header) as response:
            return await response.json()

async def change_script_status_for_users(script_name: str, status: str) -> dict:
    header = {"Auth": configs.settings.BACKEND_API_KEY}
    async with aiohttp.ClientSession() as session:
        async with session.patch(f"{BACKEND_API}/api/scripts/{script_name}/change_status_for_users?status={status}", headers=header) as response:
            return await response.json()

async def check_change_status_for_users(script_name: str) -> dict:
    header = {"Auth": configs.settings.BACKEND_API_KEY}
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{BACKEND_API}/api/scripts/{script_name}/change_status_for_users", headers=header) as response:
            return await response.json()