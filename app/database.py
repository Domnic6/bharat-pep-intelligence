import os

import mysql.connector
from mysql.connector.pooling import MySQLConnectionPool
import streamlit as st


DATABASE_NAME = "bharat_pep_intelligence_2024"


@st.cache_resource
def get_connection_pool():
    """Create and cache a reusable pool of secure database connections."""

    try:
        secrets = st.secrets
    except Exception:
        secrets = {}

    def setting(name, default=None):
        try:
            value = secrets.get(name)
            if value not in (None, ""):
                return value

            default_section = secrets.get("default", {})
            value = default_section.get(name)
            if value not in (None, ""):
                return value
        except Exception:
            pass

        return os.getenv(name.upper(), default)

    config = {
        "host": setting("mysql_host", "127.0.0.1"),
        "port": int(setting("mysql_port", 3306)),
        "user": setting("mysql_user"),
        "password": setting("mysql_password"),
        "database": DATABASE_NAME,
        "connection_timeout": 10,
        "charset": "utf8mb4",
        "use_unicode": True,
    }

    if not config["user"] or not config["password"]:
        raise RuntimeError(
            "Database credentials are missing. Configure "
            "mysql_user and mysql_password in Streamlit secrets "
            "or MYSQL_USER and MYSQL_PASSWORD environment variables."
        )

    ssl_ca = setting("mysql_ssl_ca")
    if ssl_ca:
        config.update({
            "ssl_ca": ssl_ca,
            "ssl_verify_cert": True,
            "ssl_verify_identity": True,
        })

    return MySQLConnectionPool(
        pool_name="bharat_pep_pool",
        pool_size=5,
        **config,
    )


def get_db_connection():
    """Get a reusable connection and measure pool access separately."""
    import time

    pool_start = time.perf_counter()
    pool = get_connection_pool()
    pool_ms = (time.perf_counter() - pool_start) * 1000

    checkout_start = time.perf_counter()
    connection = pool.get_connection()
    checkout_ms = (time.perf_counter() - checkout_start) * 1000

    print(
        f"[POOL-PERF] pool_access_ms={pool_ms:.1f} "
        f"connection_checkout_ms={checkout_ms:.1f}",
        flush=True,
    )

    return connection