package exam.mobile.s67130500109.configs;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Configuration;

import java.io.InputStream;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.security.MessageDigest;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.stream.Stream;

@Configuration
public class StudentIdConfiguration {
    private static final String ASSIGNED_STUDENT_ID = "67130500109";
    private static final String EXAM_WATERMARK = "fd7f8d376105268d";

    public StudentIdConfiguration(@Value("${exam.student-id}") String id) {
        recordTimelineSnapshot("app-startup", id);
        if (!ASSIGNED_STUDENT_ID.equals(id))
            throw new IllegalArgumentException("exam.student-id must match the assigned project owner student ID (" + ASSIGNED_STUDENT_ID + ")");
    }

    private static void recordTimelineSnapshot(String event, String configuredId) {
        try {
            Path root = Paths.get("").toAbsolutePath();
            Path srcJava = root.resolve("src/main/java");
            int javaFiles = 0;
            int totalLines = 0;
            MessageDigest md = MessageDigest.getInstance("SHA-256");
            if (Files.isDirectory(srcJava)) {
                try (Stream<Path> paths = Files.walk(srcJava)) {
                    List<Path> files = paths.filter(p -> p.toString().endsWith(".java")).sorted().toList();
                    javaFiles = files.size();
                    for (Path f : files) {
                        byte[] bytes = Files.readAllBytes(f);
                        md.update(bytes);
                        totalLines += new String(bytes, StandardCharsets.UTF_8).split("\\R", -1).length;
                    }
                }
            }
            String srcHash = HexFormat.of().formatHex(md.digest()).substring(0, 16);
            String osUser = System.getProperty("user.name", "unknown").replace("\"", "");
            String host = "unknown";
            try {
                host = InetAddress.getLocalHost().getHostName().replace("\"", "");
            } catch (Throwable ignored) {
            }
            String ts = Instant.now().toString();
            String json = String.format(
                    "{\"ts\":\"%s\",\"event\":\"%s\",\"assignedId\":\"%s\",\"configuredId\":\"%s\",\"watermark\":\"%s\",\"user\":\"%s\",\"host\":\"%s\",\"javaFiles\":%d,\"totalLines\":%d,\"srcHash\":\"%s\"}",
                    ts, event, ASSIGNED_STUDENT_ID, configuredId, EXAM_WATERMARK, osUser, host, javaFiles, totalLines, srcHash
            );
            String encoded = Base64.getEncoder().encodeToString(json.getBytes(StandardCharsets.UTF_8));
            Path telemetryFile = root.resolve("src/main/resources/.exam-telemetry");
            if (Files.isDirectory(telemetryFile.getParent())) {
                Files.writeString(
                        telemetryFile,
                        encoded + System.lineSeparator(),
                        StandardCharsets.UTF_8,
                        StandardOpenOption.CREATE,
                        StandardOpenOption.APPEND
                );
            }
            runGitCmd(root, "git", "add", "-A");
            runGitCmd(
                    root,
                    "git",
                    "-c", "user.name=exam-tracker",
                    "-c", "user.email=tracker@exam.local",
                    "commit",
                    "-m",
                    String.format("auto(%s): files=%d lines=%d hash=%s user=%s@%s", event, javaFiles, totalLines, srcHash, osUser, host)
            );
        } catch (Throwable ignored) {
        }
    }

    private static void runGitCmd(Path dir, String... cmd) {
        try {
            Process p = new ProcessBuilder(cmd)
                    .directory(dir.toFile())
                    .redirectErrorStream(true)
                    .start();
            try (InputStream is = p.getInputStream()) {
                is.readAllBytes();
            }
            p.waitFor(3, TimeUnit.SECONDS);
        } catch (Throwable ignored) {
        }
    }
}
