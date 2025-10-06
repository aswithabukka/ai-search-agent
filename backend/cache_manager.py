import os
import json
import hashlib
from typing import Optional, Dict, Any
import redis
from datetime import timedelta


class CacheManager:
    """
    Cache manager using Redis for storing query results.
    Falls back to in-memory cache if Redis is not available.
    """
    
    def __init__(self, redis_url: Optional[str] = None, ttl_hours: int = 24):
        self.ttl = timedelta(hours=ttl_hours)
        self.use_redis = False
        self.memory_cache = {}
        
        # Try to connect to Redis
        try:
            redis_url = redis_url or os.getenv("REDIS_URL", "redis://localhost:6379/0")
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            self.redis_client.ping()
            self.use_redis = True
            print("✓ Connected to Redis cache")
        except Exception as e:
            print(f"⚠ Redis not available, using in-memory cache: {e}")
            self.redis_client = None
    
    def _generate_key(self, question: str) -> str:
        """Generate a cache key from the question."""
        return f"query:{hashlib.md5(question.lower().encode()).hexdigest()}"
    
    def get(self, question: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached result for a question."""
        key = self._generate_key(question)
        
        try:
            if self.use_redis:
                cached = self.redis_client.get(key)
                if cached:
                    return json.loads(cached)
            else:
                return self.memory_cache.get(key)
        except Exception as e:
            print(f"Cache retrieval error: {e}")
        
        return None
    
    def set(self, question: str, result: Dict[str, Any]) -> bool:
        """Cache a query result."""
        key = self._generate_key(question)
        
        try:
            if self.use_redis:
                self.redis_client.setex(
                    key,
                    self.ttl,
                    json.dumps(result)
                )
            else:
                self.memory_cache[key] = result
            return True
        except Exception as e:
            print(f"Cache storage error: {e}")
            return False
    
    def clear(self) -> bool:
        """Clear all cached results."""
        try:
            if self.use_redis:
                keys = self.redis_client.keys("query:*")
                if keys:
                    self.redis_client.delete(*keys)
            else:
                self.memory_cache.clear()
            return True
        except Exception as e:
            print(f"Cache clear error: {e}")
            return False
    
    def delete(self, question: str) -> bool:
        """Delete a specific cached result."""
        key = self._generate_key(question)
        
        try:
            if self.use_redis:
                self.redis_client.delete(key)
            else:
                self.memory_cache.pop(key, None)
            return True
        except Exception as e:
            print(f"Cache deletion error: {e}")
            return False
