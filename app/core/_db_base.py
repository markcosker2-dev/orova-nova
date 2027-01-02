"""[A-01] Database base — connection pool, init, and query primitives.

Shared infrastructure used by all repository mixins.
"""
import os
import json
import logging
import threading
import queue
import atexit
import asyncio
from contextlib import contextmanager
from typing import Dict, List, Optional, Any

# Canonical data/DB paths (importable by other modules)
DEFAULT_DATA_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.getenv("DATA_DIR", DEFAULT_DATA_DIR)
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "orova.db")

logger = logging.getLogger(__name__)

# The one canonical schema. _init_tables creates missing tables from it, and
# _migrate_columns diffs existing tables against it (via an in-memory reference
# DB) so restored Drive snapshots from any schema era converge to this shape.
CANONICAL_SCHEMA_SQL = """
    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        business TEXT,
        owner TEXT,
        url TEXT,
        website TEXT,
        email TEXT,
        phone TEXT,
        vertical TEXT,
        status TEXT DEFAULT 'New',
        notes TEXT,
        icebreaker TEXT,
        score REAL DEFAULT 0,
        client_id INTEGER DEFAULT 0,
        email_status TEXT DEFAULT '',
        owner_title TEXT DEFAULT '',
        linkedin_url TEXT DEFAULT '',
        owner_source TEXT DEFAULT '',
        email_source TEXT DEFAULT '',
        phone_source TEXT DEFAULT '',
        phone_verified INTEGER DEFAULT 0,
        owner_confidence INTEGER DEFAULT 0,
        evidence_json TEXT DEFAULT '',
        ad_signals TEXT DEFAULT '',
        state TEXT DEFAULT '',
        -- Named principals on the licence (WA L&I 4xk5-x9j6, free). 1 means a
        -- sole operator, which business_context.json lists as a kill signal:
        -- "No payroll (solo operator) - no urgency". Measured 2026-08-09,
        -- 58.9% of WA contractors have exactly one, so this genuinely
        -- discriminates. 0 = not looked up, NOT "zero principals".
        principal_count INTEGER DEFAULT 0,
        -- General liability cover from the WA L&I insurance dataset, in dollars.
        -- The AFFORDABILITY half of the ICP (principals are the urgency half),
        -- and worth up to 20 points — the largest single component of the score.
        -- It was fetched, scored on, and then thrown away at INSERT, so no
        -- stored lead could show it and no recompute could reproduce its own
        -- stored score. 0 = never looked up, NOT "carries nothing".
        insurance_amt REAL DEFAULT 0,
        -- Calls actually placed to this lead. The Leads sheet renders it as a
        -- Called Yes/No so the owner can see at a glance who has been worked
        -- without cross-referencing the CallLog tab. 0 = never called.
        call_count INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS clients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        business_name TEXT,
        niche TEXT,
        target_location TEXT,
        is_active INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        engine_config TEXT DEFAULT ''
    );
    -- Client Engine (ADR-0029): a CLIENT's inbound Meta leads. Deliberately
    -- not the `leads` table, which holds OROVA's own prospects: the two lanes
    -- stay separate (CLAUDE.md engineering rules) and Meta's Lead Ads Terms
    -- forbid pooling one client's leads with anyone else's data.
    CREATE TABLE IF NOT EXISTS client_leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER NOT NULL,
        intake_key TEXT UNIQUE,
        source TEXT DEFAULT 'meta',
        is_demo INTEGER DEFAULT 0,
        page_id TEXT DEFAULT '',
        form_id TEXT DEFAULT '',
        ad_id TEXT DEFAULT '',
        submitted_at TEXT DEFAULT '',
        received_at TEXT DEFAULT '',
        full_name TEXT DEFAULT '',
        phone TEXT DEFAULT '',
        email TEXT DEFAULT '',
        zip TEXT DEFAULT '',
        answers_json TEXT DEFAULT '{}',
        consent_json TEXT DEFAULT '{}',
        rating TEXT DEFAULT '',
        rating_reasons TEXT DEFAULT '[]',
        reply_draft TEXT DEFAULT '',
        reply_decision TEXT DEFAULT '',
        reply_ready_at TEXT DEFAULT '',
        first_reply_at TEXT DEFAULT '',
        booked_at TEXT DEFAULT '',
        booking_slot TEXT DEFAULT '',
        outcome TEXT DEFAULT '',
        outcome_at TEXT DEFAULT '',
        opted_out_at TEXT DEFAULT '',
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        is_test INTEGER DEFAULT 0,
        durable_at TEXT DEFAULT ''
    );
    CREATE INDEX IF NOT EXISTS idx_client_leads_client ON client_leads(client_id, received_at);
    -- One row per deleted client lead: the audit log, and what stops a retried
    -- delivery or an old copy bringing the person back. No personal data.
    CREATE TABLE IF NOT EXISTS client_lead_deletions (
        record_key TEXT PRIMARY KEY,
        client_id INTEGER NOT NULL,
        lead_id INTEGER DEFAULT 0,
        deleted_at TEXT DEFAULT '',
        deleted_by TEXT DEFAULT '',
        copy_removed INTEGER DEFAULT 0
    );
    CREATE TABLE IF NOT EXISTS memories (
        id TEXT PRIMARY KEY,
        category TEXT,
        content TEXT,
        client_id INTEGER DEFAULT 0,
        embedding TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS metrics (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        client_id INTEGER DEFAULT 0,
        metric_key TEXT,
        metric_value REAL DEFAULT 0,
        recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS state_store (
        key TEXT PRIMARY KEY,
        value TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS learned_patterns (
        id TEXT PRIMARY KEY,
        task_type TEXT NOT NULL DEFAULT '',
        winning_approach TEXT NOT NULL DEFAULT '',
        client_id INTEGER NOT NULL DEFAULT 0,
        pattern_type TEXT,
        content TEXT,
        decay_score REAL DEFAULT 1.0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_used_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS client_quotas (
        client_id INTEGER PRIMARY KEY,
        apollo_credits_used INTEGER DEFAULT 0,
        apollo_credits_limit INTEGER DEFAULT 10000,
        emails_sent_today INTEGER DEFAULT 0,
        emails_daily_limit INTEGER DEFAULT 50,
        reset_date TEXT DEFAULT (date('now'))
    );
    CREATE TABLE IF NOT EXISTS outreach_outcomes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        action TEXT,
        strategy TEXT,
        niche TEXT,
        recipient TEXT,
        lead_id INTEGER,
        result TEXT,
        quality_score REAL,
        send_hour INTEGER,
        send_day INTEGER,
        metadata TEXT,
        client_id INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS learned_strategies (
        id TEXT PRIMARY KEY,
        strategy_type TEXT,
        strategy_value TEXT,
        win_rate REAL,
        sample_size INTEGER,
        confidence TEXT,
        active INTEGER DEFAULT 1,
        client_id INTEGER DEFAULT 0,
        wilson_score REAL DEFAULT 0,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS skill_versions (
        id TEXT PRIMARY KEY,
        skill_name TEXT NOT NULL,
        version_label TEXT NOT NULL,
        code_hash TEXT,
        source TEXT NOT NULL DEFAULT 'builtin',
        active INTEGER NOT NULL DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS skill_outcomes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        skill_name TEXT NOT NULL,
        version_id TEXT NOT NULL,
        outcome TEXT NOT NULL,
        latency_ms REAL,
        client_id INTEGER DEFAULT 0,
        metadata TEXT DEFAULT '{}',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE INDEX IF NOT EXISTS idx_skill_outcomes_name ON skill_outcomes(skill_name, version_id);
    CREATE TABLE IF NOT EXISTS improvement_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        subject_type TEXT NOT NULL,
        subject_name TEXT NOT NULL,
        action TEXT NOT NULL,
        rationale TEXT,
        client_id INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS drip_campaigns (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lead_id INTEGER UNIQUE,
        sequence_type TEXT,
        status TEXT DEFAULT 'active',
        current_step INTEGER DEFAULT 0,
        last_sent_at TIMESTAMP,
        next_send_at TIMESTAMP,
        client_id INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
"""


class _DBBase:
    """Base class providing connection pool management and query primitives."""

    _redis_manager = None
    _sqlite_fallback = None
    _use_redis = True
    _ready = False
    _ready_event = threading.Event()
    # Connections belonging to the CURRENT pool generation (pooled + overflow).
    # A connection checked out before a reset/swap is not in this set, so
    # return_connection closes it instead of letting it into the new pool.
    _live_conns: set = set()

    # ── Initialization ──────────────────────────────────────────────
    @classmethod
    def init_db(cls):
        try:
            from app.core.redis_manager import redis_manager
            cls._redis_manager = redis_manager
            cls._use_redis = True
            cls.mark_ready()
            logger.info("✅ FREE Database: Upstash Redis initialized")
        except ImportError:
            logger.info("ℹ️ Redis manager unavailable; using SQLite fallback.")
            cls._use_redis = False
        except Exception as e:
            logger.warning(f"⚠️  Redis init failed: {e}")
            cls._use_redis = False

        if not cls._use_redis:
            try:
                import sqlite3
                cls._db_path = DB_PATH
                cls._pool = queue.Queue(maxsize=10)
                cls._pool_lock = threading.Lock()
                cls._max_connections = 10
                cls._active_connections = 0
                cls._sqlite_fallback = True
                atexit.register(cls._close_all_connections)
                cls._init_sqlite_fallback()
            except Exception as e:
                logger.critical(f"❌ Database init failed: {e}")
                raise

    @classmethod
    def wait_for_ready(cls, timeout: float = 30.0) -> bool:
        """Wait until the database is fully initialized.
        Returns True if ready, False if timeout."""
        if cls._ready:
            return True
        ready = cls._ready_event.wait(timeout=timeout)
        cls._ready = ready
        return ready

    @classmethod
    def mark_ready(cls):
        cls._ready = True
        cls._ready_event.set()

    @classmethod
    def is_ready(cls) -> bool:
        return cls._ready

    # ── SQLite Fallback Init ──────────────────────────────────────────────
    @classmethod
    def _init_sqlite_fallback(cls):
        import sqlite3
        # Set WAL pragmas on a temporary connection, then populate the pool
        conn = sqlite3.connect(cls._db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA busy_timeout=5000")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.execute("PRAGMA cache_size=-8000")
        conn.execute("PRAGMA temp_store=MEMORY")
        conn.commit()
        cls._init_tables(conn)
        conn.close()
        # Populate a FRESH pool, then swap it in (2026-11-27). This used to
        # refill the existing queue with a blocking put(). On a re-init after
        # _close_all_connections (failed-restore reset, Drive snapshot adopt),
        # executor/worker threads still holding connections returned them to
        # that drained queue first, so the 10th put() blocked forever and the
        # app never finished startup (reproduced on starlette 1.x: ~1 boot in
        # 4 hung in queue.put). A new queue cannot be pre-filled by anyone else,
        # and connections from the old generation are closed on return.
        new_pool = queue.Queue(maxsize=cls._max_connections)
        live = set()
        for _ in range(cls._max_connections):
            pool_conn = sqlite3.connect(cls._db_path, check_same_thread=False)
            pool_conn.row_factory = sqlite3.Row
            pool_conn.execute("PRAGMA journal_mode=WAL")
            pool_conn.execute("PRAGMA busy_timeout=5000")
            pool_conn.execute("PRAGMA synchronous=NORMAL")
            pool_conn.execute("PRAGMA cache_size=-8000")
            pool_conn.execute("PRAGMA temp_store=MEMORY")
            new_pool.put_nowait(pool_conn)
            live.add(pool_conn)
        with cls._pool_lock:
            old_pool = cls._pool
            cls._pool = new_pool
            cls._live_conns = live
            cls._active_connections = 0
        # Close anything still idle in the previous generation's pool.
        if old_pool is not new_pool:
            while True:
                try:
                    old_pool.get_nowait().close()
                except queue.Empty:
                    break
                except Exception:
                    pass
        cls._ready = True
        cls._ready_event.set()
        logger.info(f"✅ SQLite ready: {cls._db_path} (pool size: {cls._max_connections})")

    @classmethod
    def reset_sqlite_fresh(cls):
        """Discard the current SQLite file (and its WAL sidecars) and re-init an
        empty DB.

        Recovery path when a restored snapshot cannot be opened: a fresh empty
        DB keeps the service up (Sheets can repopulate leads) instead of
        crashing startup with exit 3. Best-effort — never raises."""
        try:
            cls._close_all_connections()
        except Exception:
            pass
        # Remove the main DB and its -wal/-shm sidecars: leaving stale sidecars
        # behind is what corrupts a swapped-in file ("database disk image is
        # malformed"), so a clean reset must clear all three.
        for path in (cls._db_path, cls._db_path + "-wal", cls._db_path + "-shm"):
            try:
                if os.path.exists(path):
                    os.remove(path)
            except Exception as e:
                logger.warning(f"[DB] Could not remove {path} during reset: {e}")
        cls._init_sqlite_fallback()
        logger.warning("[DB] Re-initialized a fresh empty SQLite DB after an unusable restore.")

    @classmethod
    def _init_tables(cls, conn):
        conn.executescript(CANONICAL_SCHEMA_SQL)
        conn.commit()
        cls._ensure_leads_unique_index(conn)
        cls._migrate_columns(conn)

    @classmethod
    def _ensure_leads_unique_index(cls, conn):
        """Create the leads dedup index, self-healing pre-existing duplicates.

        Databases created before the UNIQUE index was introduced may already
        contain duplicate (lower(email), client_id) rows, which makes the
        CREATE UNIQUE INDEX fail and aborts the whole init. Dedupe first
        (keeping the oldest row), then create the index.

        ── The index must be PARTIAL (2026-08-02) ──────────────────────────
        This used to be a plain UNIQUE index on (lower(email), client_id), on
        the stated reasoning that "rows with NULL email are left alone —
        SQLite UNIQUE treats NULLs as distinct, so they never conflict".

        That reasoning is correct about NULL and wrong about this codebase:
        save_lead writes `lead.get("email", "")`, i.e. the EMPTY STRING, never
        NULL. `lower('') = ''` is an ordinary value, so every email-less lead
        collided with every other one. The database could hold exactly ONE
        email-less lead per client_id, and every subsequent one was silently
        discarded as `[DEDUP-UNIQUE] Race caught by UNIQUE index:` — with an
        empty address printed after the colon, which is what made it read like
        a real dedup instead of a bug.

        That is not an edge case, it is the main line: WA L&I and Yelp (ADR-0014
        seam 1, the ONLY working discovery sources) carry no email at all. It is
        the true cause of the production hunt that found 5 leads and saved 1.

        The predicate restores the intended behaviour: dedup real addresses,
        never treat "no address" as an identity.
        """
        import sqlite3
        create_sql = (
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_leads_email_client "
            "ON leads(lower(email), client_id) "
            "WHERE email IS NOT NULL AND trim(email) != ''"
        )
        # An existing index of the same name has the OLD, non-partial
        # definition, and CREATE ... IF NOT EXISTS would silently keep it.
        # Drop first so the predicate is actually applied on every deploy.
        conn.execute("DROP INDEX IF EXISTS idx_leads_email_client")
        try:
            conn.execute(create_sql)
        except sqlite3.IntegrityError:
            # Only ever delete rows that carry a REAL duplicate address. The
            # previous version of this DELETE filtered on `email IS NOT NULL`,
            # which includes '' — so the self-heal would have destroyed all but
            # one email-less lead, precisely the rows discovery now produces.
            removed = conn.execute(
                """
                DELETE FROM leads
                WHERE email IS NOT NULL AND trim(email) != '' AND client_id IS NOT NULL
                  AND id NOT IN (
                    SELECT MIN(id) FROM leads
                    WHERE email IS NOT NULL AND trim(email) != '' AND client_id IS NOT NULL
                    GROUP BY lower(email), client_id
                  )
                """
            ).rowcount
            logger.warning(
                f"⚠️ Removed {removed} duplicate lead(s) blocking idx_leads_email_client; keeping oldest row per (email, client)"
            )
            conn.execute(create_sql)
        conn.commit()

    @classmethod
    def _migrate_columns(cls, conn):
        """Reconcile existing tables against the canonical schema (idempotent).

        Restored Drive snapshots can predate current columns, and CREATE TABLE
        IF NOT EXISTS leaves an existing table's shape untouched — so every
        canonical column must be ALTER-added here when missing. A hand-kept
        migration list drifted (metrics.metric_key, state_store.updated_at
        were absent) and its CURRENT_TIMESTAMP defaults were silently rejected
        by SQLite (ADD COLUMN allows only constant defaults), which left the
        2026-07-19 production scheduler looping on `no such column`. Diffing
        against a reference DB built from CANONICAL_SCHEMA_SQL can't drift.
        Non-constant defaults are dropped from added columns; legacy rows read
        NULL there, which all queries tolerate.
        """
        import sqlite3
        ref = sqlite3.connect(":memory:")
        try:
            ref.executescript(CANONICAL_SCHEMA_SQL)
            tables = [
                r[0] for r in ref.execute(
                    "SELECT name FROM sqlite_master WHERE type='table'"
                ).fetchall()
                if not r[0].startswith("sqlite_")
            ]
            for table in tables:
                live_cols = {
                    r[1] for r in conn.execute(f'PRAGMA table_info("{table}")').fetchall()
                }
                if not live_cols:
                    continue  # freshly created by the executescript above
                for _cid, name, coltype, _notnull, dflt, _pk in ref.execute(
                    f'PRAGMA table_info("{table}")'
                ).fetchall():
                    if name in live_cols:
                        continue
                    col_def = f'"{name}" {coltype}'.strip()
                    added = False
                    if dflt is not None:
                        try:
                            conn.execute(
                                f'ALTER TABLE "{table}" ADD COLUMN {col_def} DEFAULT {dflt}'
                            )
                            added = True
                        except sqlite3.OperationalError:
                            pass  # non-constant default (CURRENT_TIMESTAMP etc.) — retry plain
                    if not added:
                        try:
                            conn.execute(f'ALTER TABLE "{table}" ADD COLUMN {col_def}')
                        except sqlite3.OperationalError as e:
                            logger.warning(f"[DB MIGRATION] Could not add {table}.{name}: {e}")
                            continue
                    logger.info(f"[DB MIGRATION] Added {table}.{name}")
            conn.commit()
        finally:
            ref.close()

        # Backfill NULL key columns in learned_patterns so the unique index
        # won't fail on legacy rows with NULL task_type/winning_approach/client_id.
        # First, deduplicate: if multiple rows would collapse to the same key
        # after backfill, keep only the one with the highest decay_score (or
        # most recent last_used_at as tiebreaker) and delete the rest.
        try:
            conn.execute("""
                DELETE FROM learned_patterns
                WHERE id NOT IN (
                    SELECT id FROM (
                        SELECT id,
                               ROW_NUMBER() OVER (
                                   PARTITION BY
                                       COALESCE(task_type, ''),
                                       COALESCE(winning_approach, ''),
                                       COALESCE(client_id, 0)
                                   ORDER BY decay_score DESC, last_used_at DESC
                               ) AS rn
                        FROM learned_patterns
                    ) WHERE rn = 1
                )
            """)
            conn.commit()
        except Exception:
            pass  # Table empty or columns missing — safe to ignore

        try:
            conn.execute(
                "UPDATE learned_patterns SET task_type = '' WHERE task_type IS NULL"
            )
            conn.execute(
                "UPDATE learned_patterns SET winning_approach = '' WHERE winning_approach IS NULL"
            )
            conn.execute(
                "UPDATE learned_patterns SET client_id = 0 WHERE client_id IS NULL"
            )
            conn.commit()
        except Exception:
            pass  # Table empty or columns missing — safe to ignore

        # Backfill created_at for existing learned_patterns rows that have NULL
        try:
            conn.execute(
                "UPDATE learned_patterns SET created_at = CURRENT_TIMESTAMP"
                " WHERE created_at IS NULL"
            )
            conn.commit()
        except Exception:
            pass  # Table empty or column missing — safe to ignore

        # Ensure created_at is auto-populated for new rows even on migrated DBs
        # where ALTER TABLE couldn't add a DEFAULT. The trigger fires on INSERT
        # only when created_at is NULL, matching the fresh-table DEFAULT behavior.
        try:
            conn.execute("""
                CREATE TRIGGER IF NOT EXISTS trg_learned_patterns_created_at
                AFTER INSERT ON learned_patterns
                FOR EACH ROW
                WHEN NEW.created_at IS NULL
                BEGIN
                    UPDATE learned_patterns SET created_at = CURRENT_TIMESTAMP
                    WHERE id = NEW.id;
                END
            """)
            conn.commit()
        except Exception:
            pass  # Trigger creation failure is non-fatal

        # Ensure unique index exists for learned_patterns upsert conflict target
        try:
            conn.execute(
                "CREATE UNIQUE INDEX IF NOT EXISTS idx_learned_patterns_unique"
                " ON learned_patterns(task_type, winning_approach, client_id)"
            )
            conn.commit()
        except Exception as exc:
            raise RuntimeError(
                f"Failed to create unique index idx_learned_patterns_unique: {exc}"
            ) from exc

    # ── Connection Pool ──────────────────────────────────────────────
    @classmethod
    def get_connection(cls):
        """Acquire a connection from the pool (blocking, with timeout).
        Always use `return_connection()` or the `connection()` context manager
        to release the connection back to the pool."""
        try:
            conn = cls._pool.get(timeout=5.0)
            with cls._pool_lock:
                cls._active_connections += 1
            return conn
        except queue.Empty:
            # Pool exhausted — create a temporary overflow connection
            import sqlite3
            logger.warning("[DB] Pool exhausted, creating overflow connection")
            conn = sqlite3.connect(cls._db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA busy_timeout=5000")
            conn.execute("PRAGMA synchronous=NORMAL")
            conn.execute("PRAGMA foreign_keys=ON")
            with cls._pool_lock:
                cls._active_connections += 1
                cls._live_conns.add(conn)
            return conn

    @classmethod
    def return_connection(cls, conn):
        """Return a connection to the pool. If pool is full, close it.

        A connection must NEVER re-enter the pool holding an open transaction
        (2026-08-02). Production symptom, from the first real hunt: five leads
        found, ONE saved, the rest dying `Error saving lead: database is locked`
        at 5-second intervals — exactly busy_timeout elapsing.

        Mechanism: _lead_repo.save_lead had `return` statements inside its
        `with cls.connection()` block that neither committed nor rolled back —
        including its `except` handler. A failed INSERT therefore handed a
        connection back to the pool still holding SQLite's write lock. Every
        later write on a different pooled connection then blocked for
        busy_timeout and failed. And because that failure is itself an
        exception on the same unguarded path, it poisoned another connection:
        self-amplifying, so the pool degrades until restart.

        Rolling back HERE rather than at each call site fixes the whole bug
        class — any current or future code that leaves a transaction open is
        contained. A rollback with nothing to roll back is a cheap no-op.

        A connection from a previous pool generation (checked out before a
        reset or snapshot swap) is closed, never pooled: it points at a file
        that has since been deleted or replaced.
        """
        with cls._pool_lock:
            current = conn in cls._live_conns
            if current:
                cls._active_connections -= 1
        if not current:
            try:
                conn.close()
            except Exception:
                pass
            return
        try:
            if getattr(conn, "in_transaction", False):
                conn.rollback()
        except Exception as e:
            # A connection we cannot clean is worse than one fewer connection:
            # drop it rather than return a poisoned one to the pool.
            logger.warning(f"[DB] Discarding connection that would not roll back: {e}")
            cls._discard_connection(conn)
            return
        try:
            cls._pool.put_nowait(conn)
        except queue.Full:
            cls._discard_connection(conn)

    @classmethod
    def _discard_connection(cls, conn):
        with cls._pool_lock:
            cls._live_conns.discard(conn)
        try:
            conn.close()
        except Exception:
            pass

    @classmethod
    @contextmanager
    def connection(cls):
        """Context manager for auto-releasing pooled connections."""
        conn = cls.get_connection()
        try:
            yield conn
        finally:
            cls.return_connection(conn)

    # ── Query Primitives ──────────────────────────────────────────────
    @classmethod
    async def query(cls, sql: str, params: tuple = None, fetchone: bool = False, fetchall: bool = False):
        loop = asyncio.get_running_loop()
        def _run():
            with cls.connection() as conn:
                try:
                    cursor = conn.cursor()
                    if params:
                        cursor.execute(sql, params)
                    else:
                        cursor.execute(sql)
                    if fetchone:
                        return cursor.fetchone()
                    if fetchall:
                        return cursor.fetchall()
                    conn.commit()
                    return {"status": "ok", "rows_affected": cursor.rowcount}
                except Exception:
                    conn.rollback()
                    raise
        return await loop.run_in_executor(None, _run)

    @classmethod
    async def fetchone(cls, sql: str, params: tuple = None):
        return await cls.query(sql, params, fetchone=True)

    @classmethod
    async def fetchall(cls, sql: str, params: tuple = None):
        return await cls.query(sql, params, fetchall=True)

    # ── Shutdown ──────────────────────────────────────────────────────
    @classmethod
    def _close_all_connections(cls):
        """Drain and close all pooled connections (shutdown, or before a file
        swap/reset). Connections still checked out are retired too: they leave
        the live set, so they are closed when returned instead of re-pooled."""
        lock = getattr(cls, "_pool_lock", None)
        if lock is not None:
            with lock:
                cls._live_conns = set()
        closed = 0
        while not cls._pool.empty():
            try:
                conn = cls._pool.get_nowait()
                conn.close()
                closed += 1
            except queue.Empty:
                break
            except Exception as e:
                logger.error(f"Error closing pooled connection: {e}")
        # This also runs from an atexit hook, when the log stream may already
        # be closed (pytest capture teardown, interpreter shutdown) — logging
        # then prints a spurious "--- Logging error ---" traceback. Suppress
        # handler errors for this one farewell line only.
        prev_raise = logging.raiseExceptions
        logging.raiseExceptions = False
        try:
            logger.info(f"Database connections closed (drained {closed} from pool)")
        finally:
            logging.raiseExceptions = prev_raise

    # register_sigterm_handler() removed 2026-11-27. It called
    # loop.add_signal_handler(SIGTERM, _close_all_connections) on uvicorn's own
    # loop, which REPLACES uvicorn's SIGTERM handler: a redeploy's SIGTERM only
    # closed the pool under the still-running app, uvicorn never began
    # shutdown, the lifespan shutdown (incl. the shutdown Drive backup) never
    # ran, and Render SIGKILLed the process ~30s later. uvicorn owns SIGTERM;
    # the atexit hook registered in init_db closes the pool after shutdown.

    @classmethod
    async def run_phase5_migrations(cls):
        with cls.connection() as conn:
            try:
                for col in ["owner", "website", "email", "phone", "vertical", "icebreaker"]:
                    try:
                        conn.execute(f"ALTER TABLE leads ADD COLUMN {col} TEXT")
                    except Exception:
                        pass  # Column already exists or unsupported
                try:
                    conn.execute("ALTER TABLE leads ADD COLUMN score REAL DEFAULT 0")
                except Exception:
                    pass  # Column already exists or unsupported
                conn.commit()
            except Exception as e:
                logger.error(f"Phase 5 migration error: {e}")

    @classmethod
    async def is_empty(cls) -> bool:
        row = await cls.fetchone("SELECT COUNT(*) as cnt FROM leads")
        return row is None or row["cnt"] == 0
