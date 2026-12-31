import java.io.IOException;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Base64;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.Statement;

/** Small source-file launcher bridge so Flask can use H2 without Python/JVM wheels. */
public final class H2Bridge {
    private H2Bridge() {}

    public static void main(String[] args) throws Exception {
        if (args.length != 3) throw new IllegalArgumentException("Expected data directory, operation, and project key");
        Path dataDir = Path.of(args[0]).toAbsolutePath();
        String operation = args[1];
        String projectKey = args[2];
        Files.createDirectories(dataDir);
        String databasePath = dataDir.resolve("atc_timetable").toString().replace('\\', '/');
        String jdbcUrl = "jdbc:h2:file:" + databasePath;

        Class.forName("org.h2.Driver");
        if (operation.equals("serve")) {
            serve(jdbcUrl, projectKey);
            return;
        }
        try (Connection connection = DriverManager.getConnection(jdbcUrl, "sa", "")) {
            createTable(connection);
            switch (operation) {
                case "health" -> System.out.print("ok");
                case "get" -> readProject(connection, projectKey);
                case "save" -> saveProject(connection, projectKey, readStdin());
                default -> throw new IllegalArgumentException("Unknown operation: " + operation);
            }
        }
    }

    private static void serve(String jdbcUrl, String projectKey) throws Exception {
        try (Connection connection = DriverManager.getConnection(jdbcUrl, "sa", "");
             BufferedReader input = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
             PrintWriter output = new PrintWriter(System.out, true, StandardCharsets.UTF_8)) {
            createTable(connection);
            String line;
            while ((line = input.readLine()) != null) {
                String[] fields = line.split("\\t", 2);
                String operation = fields[0];
                if (operation.equals("stop")) {
                    output.println("stopped");
                    break;
                }
                try {
                    switch (operation) {
                        case "health" -> {
                            try (Statement statement = connection.createStatement();
                                 ResultSet result = statement.executeQuery("SELECT 1")) {
                                result.next();
                            }
                            output.println("ok");
                        }
                        case "get" -> output.println(readProjectBase64(connection, projectKey));
                        case "save" -> {
                            String payload = fields.length == 2
                                    ? new String(Base64.getDecoder().decode(fields[1]), StandardCharsets.UTF_8)
                                    : "";
                            saveProject(connection, projectKey, payload);
                            output.println("saved");
                        }
                        default -> output.println("ERROR\tUnknown operation: " + operation);
                    }
                } catch (Exception error) {
                    output.println("ERROR\t" + error.getMessage());
                }
            }
        }
    }

    private static void createTable(Connection connection) throws Exception {
        try (Statement statement = connection.createStatement()) {
            statement.execute("CREATE TABLE IF NOT EXISTS app_project ("
                    + "project_key VARCHAR(80) PRIMARY KEY, "
                    + "payload CLOB NOT NULL, "
                    + "schema_version INTEGER NOT NULL, "
                    + "updated_at TIMESTAMP WITH TIME ZONE NOT NULL)");
        }
    }

    private static void readProject(Connection connection, String projectKey) throws Exception {
        try (PreparedStatement statement = connection.prepareStatement(
                "SELECT payload FROM app_project WHERE project_key = ?")) {
            statement.setString(1, projectKey);
            try (ResultSet result = statement.executeQuery()) {
                if (result.next()) System.out.print(result.getString(1));
            }
        }
    }

    private static String readProjectBase64(Connection connection, String projectKey) throws Exception {
        try (PreparedStatement statement = connection.prepareStatement(
                "SELECT payload FROM app_project WHERE project_key = ?")) {
            statement.setString(1, projectKey);
            try (ResultSet result = statement.executeQuery()) {
                if (!result.next()) return "";
                return Base64.getEncoder().encodeToString(result.getString(1).getBytes(StandardCharsets.UTF_8));
            }
        }
    }

    private static void saveProject(Connection connection, String projectKey, String payload) throws Exception {
        try (PreparedStatement statement = connection.prepareStatement(
                "MERGE INTO app_project (project_key, payload, schema_version, updated_at) "
                        + "KEY(project_key) VALUES (?, ?, ?, CURRENT_TIMESTAMP)")) {
            statement.setString(1, projectKey);
            statement.setString(2, payload);
            statement.setInt(3, 1);
            statement.executeUpdate();
        }
    }

    private static String readStdin() throws IOException {
        return new String(System.in.readAllBytes(), StandardCharsets.UTF_8);
    }
}
