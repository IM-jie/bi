"""
Redis service for caching API data
"""
import json
import asyncio
from typing import Optional, Any, Dict
import redis.asyncio as redis
from config import settings


class RedisService:
    """Redis service for caching operations"""
    
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self.default_expire_time = 3600  # 1 hour default expiration
    
    async def connect(self):
        """Connect to Redis"""
        try:
            self.redis_client = redis.from_url(
                settings.REDIS_URL,
                encoding="utf-8",
                decode_responses=True
            )
            # Test connection
            await self.redis_client.ping()
            print("✅ Connected to Redis successfully")
        except Exception as e:
            print(f"⚠️  Redis not available: {e}")
            print("⚠️  Continuing without Redis cache...")
            self.redis_client = None
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis_client:
            await self.redis_client.close()
    
    async def get(self, key: str) -> Optional[Any]:
        """Get data from cache"""
        if not self.redis_client:
            return None
        
        try:
            data = await self.redis_client.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            print(f"❌ Redis get error: {e}")
            return None
    
    async def set(self, key: str, value: Any, expire_time: Optional[int] = None) -> bool:
        """Set data in cache with optional expiration"""
        if not self.redis_client:
            return False
        
        try:
            expire = expire_time or self.default_expire_time
            await self.redis_client.setex(
                key, 
                expire, 
                json.dumps(value, ensure_ascii=False)
            )
            return True
        except Exception as e:
            print(f"❌ Redis set error: {e}")
            return False
    
    async def delete(self, key: str) -> bool:
        """Delete data from cache"""
        if not self.redis_client:
            return False
        
        try:
            result = await self.redis_client.delete(key)
            return result > 0
        except Exception as e:
            print(f"❌ Redis delete error: {e}")
            return False
    
    async def clear_all(self) -> bool:
        """Clear all cache data"""
        if not self.redis_client:
            return False
        
        try:
            await self.redis_client.flushdb()
            return True
        except Exception as e:
            print(f"❌ Redis clear all error: {e}")
            return False
    
    async def get_keys(self, pattern: str = "*") -> list:
        """Get all keys matching pattern"""
        if not self.redis_client:
            return []
        
        try:
            keys = await self.redis_client.keys(pattern)
            return keys
        except Exception as e:
            print(f"❌ Redis get keys error: {e}")
            return []
    
    def generate_cache_key(self, url: str, method: str = "GET", headers: Optional[Dict] = None) -> str:
        """Generate cache key for API request"""
        # Create a unique key based on URL, method, and headers
        key_parts = [f"api:{method.lower()}:{url}"]
        if headers:
            # Sort headers for consistent key generation
            sorted_headers = sorted(headers.items())
            header_str = ":".join([f"{k}={v}" for k, v in sorted_headers])
            key_parts.append(f"headers:{hash(header_str)}")
        
        return ":".join(key_parts)


# Global Redis service instance
redis_service = RedisService()
