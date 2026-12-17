
from app.core.redis_service import check_redis_connection


try:
    if check_redis_connection():
        print("Redis connection successful!")
    else:
        print("Redis connection failed.")

except Exception as error:
    print("Redis connection error:")
    print(error)
