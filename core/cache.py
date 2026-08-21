import json
from core.redis import redis_client

CART_TTL = 300

def cart_cache_key(user_id:int)->str:
    return f"cart:user:{user_id}"

def get_cart_cache(user_id:int):
    data = redis_client.get(cart_cache_key(user_id))
    if data:
        return json.loads(data)
    return None

def set_cart_cache(user_id:int,cart_data:dict):
    redis_client.set(cart_cache_key(user_id),json.dumps(cart_data),ex=CART_TTL)

def invalidate_cart_cache(user_id:int):
    redis_client.delete(cart_cache_key(user_id))
