import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.DatabaseMetaData;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.Properties;

public class SchemaSnapshot {
    static final String[] TABLE_TYPES = {"TABLE", "VIEW"};

    public static void main(String[] args) throws Exception {
        if (args.length < 4 || args.length > 5) {
            throw new IllegalArgumentException("Usage: SchemaSnapshot <environment-label> <catalog|-> <schema|-> <output.jsonl> [exact-table]");
        }
        Properties credentials = new Properties();
        credentials.setProperty("user", requireEnv("KB_JDBC_USER"));
        String password = System.getenv("KB_JDBC_PASSWORD");
        if (password != null) credentials.setProperty("password", password);
        List<String> objects = new ArrayList<>();
        try (Connection connection = DriverManager.getConnection(requireEnv("KB_JDBC_URL"), credentials)) {
            connection.setReadOnly(true);
            DatabaseMetaData db = connection.getMetaData();
            String catalog = args[1].equals("-") ? connection.getCatalog() : args[1];
            String schema = args[2].equals("-") ? connection.getSchema() : args[2];
            if (catalog == null && schema == null) {
                throw new IllegalArgumentException("Specify at least one catalog or schema explicitly");
            }
            String table = args.length == 5 ? args[4] : null;
            List<Table> tables = new ArrayList<>();
            try (ResultSet rows = db.getTables(catalog, pattern(db, schema), pattern(db, table), TABLE_TYPES)) {
                while (rows.next()) {
                    if (catalog != null && !Objects.equals(catalog, rows.getString("TABLE_CAT"))) continue;
                    if (schema != null && !Objects.equals(schema, rows.getString("TABLE_SCHEM"))) continue;
                    String name = rows.getString("TABLE_NAME");
                    if (table != null && !table.equals(name)) continue;
                    tables.add(new Table(rows.getString("TABLE_CAT"), rows.getString("TABLE_SCHEM"), name,
                                         rows.getString("TABLE_TYPE")));
                }
            }
            if (tables.isEmpty()) throw new IllegalArgumentException("No visible tables or views match the scope");
            for (Table target : tables) collect(db, target, objects);
            objects.sort(String::compareTo);
            objects.add(0, record("kind", "snapshot", "environment", args[0], "captured_at", Instant.now().toString(),
                                  "engine", db.getDatabaseProductName(), "catalog", catalog, "schema", schema));
        } catch (SQLException error) {
            throw new IllegalStateException("JDBC inspection failed (SQL state " + error.getSQLState() + ")");
        }
        Path output = Path.of(args[3]).toAbsolutePath();
        Files.createDirectories(output.getParent());
        Files.write(output, objects, StandardCharsets.UTF_8);
        System.out.println("Wrote " + (objects.size() - 1) + " metadata records to " + output);
    }

    static void collect(DatabaseMetaData db, Table table, List<String> objects) throws SQLException {
        objects.add(table.row("table", "type", table.type));
        try (ResultSet rows = db.getColumns(table.catalog, pattern(db, table.schema), pattern(db, table.name), null)) {
            while (rows.next()) {
                if (!table.name.equals(rows.getString("TABLE_NAME")) ||
                    !Objects.equals(table.schema, rows.getString("TABLE_SCHEM")) ||
                    !Objects.equals(table.catalog, rows.getString("TABLE_CAT"))) continue;
                objects.add(table.row("column", "column", rows.getString("COLUMN_NAME"), "type", rows.getString("TYPE_NAME"),
                                      "nullable", rows.getString("IS_NULLABLE"), "position", rows.getString("ORDINAL_POSITION")));
            }
        }
        try (ResultSet rows = db.getPrimaryKeys(table.catalog, table.schema, table.name)) {
            while (rows.next()) objects.add(table.row("primary_key", "name", rows.getString("PK_NAME"),
                "column", rows.getString("COLUMN_NAME"), "position", rows.getString("KEY_SEQ")));
        }
        try (ResultSet rows = db.getImportedKeys(table.catalog, table.schema, table.name)) {
            while (rows.next()) objects.add(table.row("foreign_key", "name", rows.getString("FK_NAME"),
                "column", rows.getString("FKCOLUMN_NAME"), "position", rows.getString("KEY_SEQ"),
                "referenced_catalog", rows.getString("PKTABLE_CAT"), "referenced_schema", rows.getString("PKTABLE_SCHEM"),
                "referenced_table", rows.getString("PKTABLE_NAME"), "referenced_column", rows.getString("PKCOLUMN_NAME")));
        }
        try (ResultSet rows = db.getIndexInfo(table.catalog, table.schema, table.name, false, true)) {
            while (rows.next()) {
                if (rows.getShort("TYPE") == DatabaseMetaData.tableIndexStatistic) continue;
                objects.add(table.row("index", "name", rows.getString("INDEX_NAME"), "column", rows.getString("COLUMN_NAME"),
                                      "non_unique", rows.getString("NON_UNIQUE"), "position", rows.getString("ORDINAL_POSITION")));
            }
        }
    }

    static String pattern(DatabaseMetaData db, String value) throws SQLException {
        if (value == null) return null;
        String escape = db.getSearchStringEscape();
        if (escape == null || escape.isEmpty()) return value;
        return value.replace(escape, escape + escape).replace("%", escape + "%").replace("_", escape + "_");
    }

    static String requireEnv(String name) {
        String value = System.getenv(name);
        if (value == null || value.isBlank()) throw new IllegalArgumentException("Set " + name);
        return value;
    }

    static String record(String... pairs) {
        List<String> parts = new ArrayList<>();
        for (int i = 0; i < pairs.length; i += 2) parts.add(quote(pairs[i]) + ":" + quote(pairs[i + 1]));
        return "{" + String.join(",", parts) + "}";
    }

    static String quote(String value) {
        if (value == null) return "null";
        StringBuilder out = new StringBuilder("\"");
        for (char ch : value.toCharArray()) {
            if (ch == '"' || ch == '\\') out.append('\\').append(ch);
            else if (ch < 32 || Character.isSurrogate(ch)) out.append(String.format("\\u%04x", (int) ch));
            else out.append(ch);
        }
        return out.append('"').toString();
    }

    record Table(String catalog, String schema, String name, String type) {
        String row(String kind, String... values) {
            String[] pairs = {"kind", kind, "catalog", catalog, "schema", schema, "table", name};
            String[] combined = java.util.Arrays.copyOf(pairs, pairs.length + values.length);
            System.arraycopy(values, 0, combined, pairs.length, values.length);
            return SchemaSnapshot.record(combined);
        }
    }
}
