"""Security service for IP blocking and failed login tracking."""
import logging
from flask import current_app

log = logging.getLogger("webapp.security")

MAX_FAILED_LOGINS = 5
IP_BLOCK_TTL_SECONDS = 900  # 15 minutes


class SecurityService:
    """Handle IP blocking and failed login attempts."""
    
    @staticmethod
    def record_failed_login(ip: str):
        """Increment failed login counter for IP."""
        redis_client = current_app.extensions["redis"]
        failed_key = f"failed_login:{ip}"
        
        # Increment counter
        count = redis_client.incr(failed_key)
        
        # Set expiry on first failed attempt
        if count == 1:
            redis_client.expire(failed_key, IP_BLOCK_TTL_SECONDS)
        
        log.warning("Failed login from IP %s (count=%d/%d)", ip, count, MAX_FAILED_LOGINS)
        
        # Block IP after MAX_FAILED_LOGINS attempts
        if count >= MAX_FAILED_LOGINS:
            SecurityService.block_ip(ip)
            return True
        
        return False
    
    @staticmethod
    def block_ip(ip: str):
        """Block IP address."""
        redis_client = current_app.extensions["redis"]
        blocklist_key = f"blocklist:{ip}"
        
        redis_client.set(blocklist_key, "1", ex=IP_BLOCK_TTL_SECONDS)
        log.error("IP %s blocked for %d seconds", ip, IP_BLOCK_TTL_SECONDS)
    
    @staticmethod
    def is_ip_blocked(ip: str) -> bool:
        """Check if IP is blocked."""
        redis_client = current_app.extensions["redis"]
        blocklist_key = f"blocklist:{ip}"
        return redis_client.exists(blocklist_key) > 0
    
    @staticmethod
    def reset_failed_logins(ip: str):
        """Clear failed login counter after successful login."""
        redis_client = current_app.extensions["redis"]
        failed_key = f"failed_login:{ip}"
        redis_client.delete(failed_key)
        log.info("Failed login counter reset for IP %s", ip)
    
    @staticmethod
    def get_failed_login_count(ip: str) -> int:
        """Get current failed login count for IP."""
        redis_client = current_app.extensions["redis"]
        failed_key = f"failed_login:{ip}"
        count = redis_client.get(failed_key)
        return int(count) if count else 0
