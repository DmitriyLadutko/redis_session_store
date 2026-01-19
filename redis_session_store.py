import json
import logging

from odoo import http, tools

_logger = logging.getLogger(__name__)

SESSION_LIVE_TIME = 60 * 60 * 24


def _enable_redis_check_():
    return bool(tools.config.get('enable_redis'))


if _enable_redis_check_():
    import redis


    class RedisSessionStore(http.FilesystemSessionStore):

        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)

            self.expire = kwargs.get('expire', SESSION_LIVE_TIME)
            self.prefix = kwargs.get('prefix', '')
            self._redis = None

            client = self._get_redis()
            if not client:
                raise RuntimeError("Redis unavailable")

        def _get_redis(self):
            if self._redis:
                return self._redis

            try:
                client = redis.Redis(
                    host=tools.config.get('redis_host', 'localhost'),
                    port=int(tools.config.get('redis_port', 6379)),
                    db=int(tools.config.get('redis_dbindex', 1)),
                    password=tools.config.get('redis_pass'),
                )
                client.ping()
                self._redis = client
                return client
            except redis.RedisError:
                _logger.error("Redis unavailable, using empty session")
                return None

        def _key(self, sid):
            return f"{self.prefix}{sid}".encode()

        @staticmethod
        def _serialize(session):
            return json.dumps(dict(session)).encode()

        @staticmethod
        def _deserialize(data):
            return json.loads(data.decode()) if data else {}

        def save(self, session):
            redis_client = self._get_redis()
            if not redis_client:
                return

            try:
                redis_client.setex(
                    self._key(session.sid),
                    self.expire,
                    self._serialize(session),
                )
            except redis.RedisError:
                _logger.exception("Failed to save session %s", session.sid)

        def get(self, sid):
            redis_client = self._get_redis()
            data = {}

            if redis_client:
                try:
                    key = redis_client.get(self._key(sid))
                    if key:
                        redis_client.expire(self._key(sid), self.expire)
                        data = self._deserialize(key)
                except redis.RedisError:
                    _logger.exception("Failed to read session %s", sid)

            return self.session_class(data, sid, False)

        def delete(self, session):
            redis_client = self._get_redis()
            if not redis_client:
                return
            try:
                redis_client.delete(self._key(session.sid))
            except redis.RedisError:
                _logger.exception("Failed to delete session %s", session.sid)


    try:
        http.root.session_store = RedisSessionStore(
            session_class=http.Session,
            renew_missing=True,
        )
        _logger.info("Redis session store enabled")
    except Exception:
        import odoo.http as http_module

        _logger.warning("Fallback to filesystem session store")
        http.root.session_store = http_module.FilesystemSessionStore(
            session_class=http_module.Session,
            renew_missing=True,
        )
