"""Run the JDBC collector against a disposable H2 database and verify its scope."""

import argparse
import json
import os
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("driver", type=Path, help="Path to an H2 JDBC JAR")
    parser.add_argument("--jdk", type=Path, help="JDK installation directory")
    args = parser.parse_args()
    java = str(args.jdk / "bin" / "java") if args.jdk else "java"
    javac = str(args.jdk / "bin" / "javac") if args.jdk else "javac"
    driver = str(args.driver.resolve(strict=True))
    with TemporaryDirectory(prefix="kb-jdbc-") as directory:
        root = Path(directory)
        url = "jdbc:h2:file:" + (root / "fixture").as_posix()
        sql = ("CREATE TABLE CUSTOMER (ID INT PRIMARY KEY); "
               "CREATE TABLE ORDERS (ID INT PRIMARY KEY, CUSTOMER_ID INT REFERENCES CUSTOMER(ID)); "
               "CREATE INDEX ORDER_CUSTOMER_IDX ON ORDERS(CUSTOMER_ID); "
               "INSERT INTO CUSTOMER VALUES (8675309)")
        subprocess.run([java, "-cp", driver, "org.h2.tools.Shell", "-url", url, "-user", "sa",
                        "-sql", sql], check=True, capture_output=True)
        subprocess.run([javac, "--release", "17", "-d", directory, str(ROOT / "tools/SchemaSnapshot.java")], check=True)
        output = root / "schema.jsonl"
        env = dict(os.environ, KB_JDBC_URL=url + ";IFEXISTS=TRUE", KB_JDBC_USER="sa", KB_JDBC_PASSWORD="")
        subprocess.run([java, "-cp", os.pathsep.join((directory, driver)), "SchemaSnapshot",
                        "fixture", "-", "PUBLIC", str(output), "ORDERS"], env=env, check=True)
        content = output.read_text(encoding="utf-8")
        header, *objects = map(json.loads, content.splitlines())
        assert header["environment"] == "fixture" and header["schema"] == "PUBLIC"
        assert {item["table"] for item in objects} == {"ORDERS"}
        assert {item["kind"] for item in objects} == {"table", "column", "primary_key", "foreign_key", "index"}
        assert any(item["kind"] == "foreign_key" and item["referenced_table"] == "CUSTOMER" for item in objects)
        assert any(item.get("name") == "ORDER_CUSTOMER_IDX" for item in objects)
        assert "8675309" not in content
        print("PASS: JDBC metadata included PK/FK/index, respected exact table scope and excluded fixture rows")


if __name__ == "__main__":
    main()
