import httpx
import os
from typing import Any, Dict
import logging
import sys 
from dotenv import load_dotenv

# --- LOGGER SETUP ---

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
    stream=sys.stderr 
)
logger = logging.getLogger("mcp-aa")

load_dotenv()

CR_BASE = os.getenv("CR_BASE_URL")
CR_USER = os.getenv("CR_USERNAME")
CR_PASS = os.getenv("CR_PASSWORD")

class ControlRoomClient:
    def __init__(self):
        self.token: str | None = None
        self.client = httpx.Client(timeout=30)
        logger.info("ControlRoomClient initialized")

    def authenticate(self) -> None:
        logger.info(f"Attempting to authenticate user: {CR_USER}")
        try:
            resp = self.client.post(
                f"{CR_BASE}v2/authentication",
                json={
                    "username": CR_USER,
                    "password": CR_PASS
                }
            )
            resp.raise_for_status() 
            
            data = resp.json()
            self.token = data.get("token")
            logger.info("Authentication successful")
        except Exception as e:
            logger.error(f"Authentication failed: {e}")
            raise

    def request(
        self,
        method: str,
        path: str,
        json: Dict[str, Any] | None = None
    ) -> Dict[str, Any]:

        if not self.token:
            self.authenticate()

        logger.info(f"Making {method} request to {path}")
        logger.info(f"selfjson{json}")
        
        resp = self.client.request(
            method,
            f"{CR_BASE}{path}",
            headers={
                "X-Authorization": self.token,
                "Content-Type": "application/json"
            },
            json=json
        )
        logger.info(f"token: {self.token}")

        if resp.status_code == 401:
            logger.warning("Token expired, re-authenticating...")
            self.token = None
            return self.request(method, path, json)
        
        logger.info(f"Response Status: {resp.status_code}")
        
        return resp.json()