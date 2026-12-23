"""Back up a database with deploy/backup.sh, restore it with deploy/restore.sh and compare every table.

    python tools/restore_test.py postgresql://USER:PASSWORD@127.0.0.1:5432/postgres

The URL is of a local PostgreSQL where the user may create databases. Two scratch databases (kundli_rt_src_*,
kundli_rt_dst_*) are made and dropped again. Needs pg_dump, pg_restore, psql and gpg on the PATH.
"""

import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

ROOT = Path(__file__).resolve().parents[1]
MARK = "स्नेहा-restore-test"


def sql(url, statement: str, **values) -> list:
    engine = create_engine(url.set(drivername="postgresql+pg8000"), isolation_level="AUTOCOMMIT")
    try:
        with engine.connect() as c:
            result = c.execute(text(statement), values)
            return list(result) if result.returns_rows else []
    finally:
        engine.dispose()


def snapshot(url) -> dict:
    """Every table's row count and a digest of its rows, and the sequences."""
    out = {}
    for (table,) in sql(url, "select tablename from pg_tables where schemaname = 'public' order by 1"):
        digest = "md5(coalesce(string_agg(t::text, chr(10) order by t::text), ''))"
        out[table] = tuple(sql(url, f'select count(*), {digest} from "{table}" t')[0])  # noqa: S608
    out["(sequences)"] = sql(url, "select sequencename, last_value from pg_sequences order by 1")
    # index names only: PostgreSQL rewrites the casts in the definition of a reloaded partial index
    indexes = ("select tablename, indexname, indexdef like 'CREATE UNIQUE%' from pg_indexes"
               " where schemaname = 'public' order by 1, 2")  # fmt: skip
    out["(constraints and indexes)"] = sql(url, "select conname from pg_constraint order by 1") + sql(url, indexes)
    return out


def run(script: str, env: dict, *args: str, ok: bool = True) -> str:
    done = subprocess.run(["bash", str(ROOT / "deploy" / script), *args], env=env, capture_output=True, text=True)  # noqa: S603, S607
    if (done.returncode == 0) != ok:
        raise SystemExit(f"{script} {args}: exit {done.returncode}\n{done.stdout}{done.stderr}")
    return done.stdout


def seal(env: dict, plain: Path) -> Path:
    out = plain.with_suffix(".dump.gpg")
    subprocess.run(["gpg", "--batch", "--yes", "--quiet", "--pinentry-mode", "loopback", "--passphrase-file",  # noqa: S603, S607
                    env["BACKUP_PASSPHRASE_FILE"], "--symmetric", "--output", str(out), str(plain)],
                   env=env, check=True)  # fmt: skip
    return out


def unrestorable(env: dict, tmp: Path, admin, tag: str, libpq):
    """Files that decrypt well and still cannot be restored."""
    (tmp / "garbage").write_bytes(b"not a dump")
    yield "not a dump", seal(env, tmp / "garbage")

    bad = admin.set(database=f"kundli_rt_bad_{tag}")
    sql(admin, f'create database "{bad.database}"')
    try:
        dump = lambda out: subprocess.run(  # noqa: E731, S603
            ["pg_dump", "--format=custom", "--compress=0", "-d", libpq(bad), "-f", str(out)], check=True  # noqa: S607
        )  # fmt: skip
        sql(bad, "create table t (v text)")
        sql(bad, "insert into t select repeat('x', 200) from generate_series(1, 2000)")
        dump(tmp / "whole")
        whole = (tmp / "whole").read_bytes()
        (tmp / "cut").write_bytes(whole[: len(whole) // 2])  # the table of contents is there, the rows are not all
        yield "cut short before encryption", seal(env, tmp / "cut")

        # reads well and fails while running: the rows no longer pass the table's own check
        sql(bad, "create function ok() returns boolean language sql as 'select true'")
        sql(bad, "alter table t add constraint t_ok check (public.ok())")
        sql(bad, "create or replace function ok() returns boolean language sql as 'select false'")
        dump(tmp / "failing")
        yield "fails while running", seal(env, tmp / "failing")
    finally:
        sql(admin, f'drop database if exists "{bad.database}" with (force)')


def offsite(env: dict, tmp: Path) -> None:
    """A copy elsewhere, expiring like the local one; a failed copy is reported by watch.sh."""
    away = tmp / "away"
    away.mkdir()
    old = "kundli-20200101-000000.dump.gpg"
    for folder in (away, tmp / "backups"):
        (folder / old).write_bytes(b"x")
        os.utime(folder / old, (1_577_836_800, 1_577_836_800))
    (away / "unrelated.txt").write_text("kept", encoding="utf-8")
    # a longer keep time than the privacy notice promises is cut to 14 days
    env = env | {"BACKUP_OFFSITE": str(away), "BACKUP_KEEP_DAYS": "400", "DOMAIN": "kundli.invalid", "ALERT_CMD": ""}
    time.sleep(1.1)  # file names go to the second
    run("backup.sh", env)
    names = sorted(p.name for p in away.iterdir())
    assert old not in names and "unrelated.txt" in names and len(names) == 2, names
    assert not (tmp / "backups" / old).exists()
    stamp = tmp / "backups" / ".last-offsite"
    assert stamp.is_file()
    assert "offsite" not in run("watch.sh", env, ok=False)  # other things are wrong here (no server), not this

    os.utime(stamp, (1_577_836_800, 1_577_836_800))
    time.sleep(1.1)
    run("backup.sh", env | {"BACKUP_OFFSITE": str(tmp / "no" / "such" / "place")}, ok=False)
    assert "no offsite backup copy" in run("watch.sh", env, ok=False)


def main() -> None:
    admin = make_url(sys.argv[1])
    if admin.host not in ("127.0.0.1", "localhost"):
        raise SystemExit("refusing: a local database server only")
    tag = secrets.token_hex(4)
    source, target = admin.set(database=f"kundli_rt_src_{tag}"), admin.set(database=f"kundli_rt_dst_{tag}")
    libpq = lambda u: u.set(drivername="postgresql").render_as_string(hide_password=False)  # noqa: E731
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        (tmp / "pass").write_text(secrets.token_hex(32), encoding="utf-8")
        (tmp / "wrong").write_text("not-the-passphrase", encoding="utf-8")
        env = os.environ | {
            "BACKUP_DIR": str(tmp / "backups"), "BACKUP_PASSPHRASE_FILE": str(tmp / "pass"), "BACKUP_OFFSITE": "",
            "BACKUP_GPG_RECIPIENT": "", "BACKUP_DB_URL": libpq(source), "RESTORE_DB_URL": libpq(target),
            "GNUPGHOME": str(tmp), "PYTHONPATH": str(ROOT),
            "DATABASE_URL": source.set(drivername="postgresql+pg8000").render_as_string(hide_password=False),
        }  # fmt: skip
        try:
            for url in (source, target):
                sql(admin, f'create database "{url.database}"')
            subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], cwd=ROOT, env=env, check=True,  # noqa: S603
                           capture_output=True)  # fmt: skip
            flag = "insert into feature_flags (name, enabled, updated_at) values (:n, true, now())"
            sql(source, flag, n=MARK)  # Devanagari must survive
            sql(source, "insert into places (id, name, district, state, country, latitude, longitude, population)"
                        " values (1, 'Pune', '', '', 'IN', 18.5, 73.8, 1)")  # fmt: skip
            before = snapshot(source)

            run("backup.sh", env)
            (file,) = (tmp / "backups").glob("*.dump.gpg")
            content = file.read_bytes()
            assert MARK.encode() not in content and not content.startswith(b"PGDMP"), "the backup is not encrypted"
            assert file.stat().st_mode & 0o077 == 0, "the backup is readable by others"
            run("backup.sh", env | {"BACKUP_PASSPHRASE_FILE": ""}, ok=False)  # never an unencrypted backup

            run("restore.sh", env | {"BACKUP_PASSPHRASE_FILE": str(tmp / "wrong")}, str(file), ok=False)
            damaged = tmp / "damaged.dump.gpg"
            damaged.write_bytes(content[: len(content) // 2])
            run("restore.sh", env, str(damaged), ok=False)
            assert snapshot(target).keys() == {"(sequences)", "(constraints and indexes)"}, "a bad file wrote data"

            # the database is elsewhere: never fall back to the local one
            said = run("restore.sh", env | {"RESTORE_DB_URL": ""}, str(file), ok=False)
            assert "restored" not in said

            run("restore.sh", env, str(file))
            run("restore.sh", env, str(file), ok=False)  # not empty, and no --replace
            said = run("restore.sh", env, str(file), "--replace")
            assert "target: postgresql://" in said and (not source.password or f":{source.password}@" not in said)
            good = snapshot(target)
            for name, broken in unrestorable(env, tmp, admin, tag, libpq):
                run("restore.sh", env, str(broken), "--replace", ok=False)
                assert snapshot(target) == good, f"{name}: a failed --replace changed the database"
            # the connection dies part-way, inside a table's rows: psql sees a clean end of input and must not commit
            (tmp / "bin").mkdir()
            wrapper, real = tmp / "bin" / "psql", shutil.which("psql")
            cut = 'awk \'{print} rows && $0 != "\\\\." {exit} {rows = /^COPY /}\''  # stop after a first data row
            wrapper.write_text(f'#!/bin/bash\nif [[ " $* " == *" -f - "* ]]; then {cut} | "{real}" "$@"\n'
                               f'else exec "{real}" "$@"; fi\n')  # fmt: skip
            wrapper.chmod(0o755)
            path = {"PATH": f"{tmp / 'bin'}:{env['PATH']}"}
            subprocess.run(  # noqa: S603
                ["bash", str(ROOT / "deploy" / "restore.sh"), str(file), "--replace"],  # noqa: S607
                env=env | path, capture_output=True, check=False)  # fmt: skip
            assert snapshot(target) == good, "a cut-off restore changed the database"
            offsite(env, tmp)
            after = snapshot(target)
            # place names are left out of backups on purpose
            assert after["places"][0] == 0
            differences = [k for k in before.keys() | after.keys()
                           if k not in ("places", "place_names") and before.get(k) != after.get(k)]  # fmt: skip
            assert not differences, differences
            print(f"OK: {len(after) - 2} tables restored identically; encrypted, damaged and wrong-key files refused")
        finally:
            subprocess.run(["gpgconf", "--kill", "all"], env=env, check=False)  # noqa: S603, S607
            for url in (source, target):
                sql(admin, f'drop database if exists "{url.database}" with (force)')


if __name__ == "__main__":
    main()
