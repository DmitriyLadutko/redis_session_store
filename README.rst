Redis Session Store for Odoo
============================

This module enables Redis-backed session storage for Odoo, providing faster session handling and persistence. If Redis is unavailable, it automatically falls back to the default filesystem session store.

Features
--------

- Stores Odoo HTTP sessions in Redis.
- Automatic fallback to filesystem if Redis is unavailable.
- Configurable session expiration and Redis connection settings.
- Transparent integration with Odoo’s ``http`` session system.

Requirements
------------

- Odoo 14 or later (tested on 14+)
- Python packages:
  - ``redis``
- Redis server (optional but recommended for production)

Installation
------------

1. Copy the module into your Odoo ``addons`` directory.
2. Install the ``redis`` Python package if not already installed:

.. code-block:: bash

   pip install redis

3. Add Redis configuration to your Odoo configuration file (``odoo.conf``):

.. code-block:: ini

   [options]
   enable_redis = True
   redis_host = localhost
   redis_port = 6379
   redis_dbindex = 1
   redis_pass = your_password_here

- ``enable_redis``: Enables Redis session storage. Set to ``True``.
- ``redis_host``: Redis server host (default ``localhost``).
- ``redis_port``: Redis server port (default ``6379``).
- ``redis_dbindex``: Redis database index (default ``1``).
- ``redis_pass``: Redis password (optional).

4. Restart your Odoo server.

Usage
-----

Once installed and enabled via configuration, sessions will automatically be stored in Redis. There is no additional API or interface required.

- Session lifetime is configurable via the module (``SESSION_LIVE_TIME``, default 24 hours).
- Logs will indicate whether Redis is being used or the system has fallen back to filesystem storage.

Troubleshooting
---------------

- If Redis is not reachable or misconfigured, the module will log an error and fallback to the filesystem session store.
- Ensure the ``redis`` Python library is installed and Redis server is running.
