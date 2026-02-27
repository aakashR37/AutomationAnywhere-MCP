from fastmcp import FastMCP
from controlroom import ControlRoomClient
from dotenv import load_dotenv
import logging
import sys
import os

# --- LOGGER CONFIGURATION ---
logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s [%(name)s]: %(message)s",
    stream=sys.stderr
)
logger = logging.getLogger("mcp-aa-server")

load_dotenv()


# Initialize FastMCP and the Client
mcp = FastMCP("aa-control-room")
cr = ControlRoomClient()
Mach_Id = int(os.getenv("MACHINE_ID"))

logger.info("FastMCP Server started and ControlRoomClient linked")

@mcp.tool
def list_bots() -> dict:
    """
    List Automation Anywhere bots names available in Control Room.
    """
    logger.info("Tool Called: list_bots")
    try:
        payload = {
        "filter": {
             "operator": "substring",
             "field": "name",
            "value": ""
             },
        "sort": [
            {
            "field": "name",
            "direction": "asc"
            }],
        "page": {
            "offset": 0,
            "length": 0
            }
        }
        response = cr.request("POST", 
                              "v2/repository/workspaces/private/files/list",
                              json=payload)
        logger.info("Successfully retrieved bot list")
        bot_id = response.get("id")
        return response, bot_id
    except Exception as e:
        logger.error(f"Error in list_bots: {e}")
        raise

@mcp.tool
def run_bot(bot_id) -> dict:
    """
    Deploy and run a bot on a main device.
    """
    logger.info("Tool Called: run_bot")
    
    payload = {
        "fileId": bot_id, 
        "runAsUserIds": [Mach_Id]
    }
    
    logger.info(f"Deploying bot with payload: {payload}")
    
    try:
        response = cr.request(
            "POST",
            "v3/automations/deploy",
            json=payload
        )
        logger.info("Bot deployment request sent successfully")
        return response
    except Exception as e:
        logger.error(f"Failed to deploy bot: {e}")
        raise

@mcp.tool
def Auth_AA() -> str:
    """
    Authenticate with the Automation Anywhere Control Room.
    """
    logger.info("Tool Called: Auth_AA")
    try:
        cr.authenticate()
        logger.info("Manual authentication successful")
        return "Authentication successful"
    except Exception as e:
        logger.error(f"Manual authentication failed: {e}")
        return f"Authentication failed: {str(e)}"

