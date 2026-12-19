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
    """Get a reusable connection from the cached database pool."""
    return get_connection_pool().get_connection()
