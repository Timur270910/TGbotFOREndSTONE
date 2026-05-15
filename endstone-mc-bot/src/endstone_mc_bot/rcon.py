import asyncio
from typing import Optional
import aiorcon


class RCONHandler:
    """RCON client handler for Minecraft server communication."""
    
    def __init__(self, host: str, port: int, password: str):
        self.host = host
        self.port = port
        self.password = password
        self.client = None
        self.connected = False
    
    async def connect(self) -> bool:
        """Connect to RCON server."""
        try:
            self.client = aiorcon.RCONClient(self.host, self.port, self.password)
            await self.client.connect()
            self.connected = True
            return True
        except Exception as e:
            print(f"RCON connection failed: {e}")
            self.connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from RCON server."""
        if self.client and self.connected:
            try:
                await self.client.close()
            except Exception as e:
                print(f"RCON disconnect error: {e}")
            finally:
                self.connected = False
                self.client = None
    
    async def send_command(self, command: str) -> str:
        """Send command to server via RCON and return response."""
        if not self.connected or not self.client:
            return "Error: Not connected to RCON"
        
        try:
            response = await self.client.send(command)
            return response if response else "Command executed (no output)"
        except Exception as e:
            return f"RCON error: {str(e)}"
    
    async def execute(self, command: str) -> str:
        """Alias for send_command."""
        return await self.send_command(command)
