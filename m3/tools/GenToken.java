import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.KeyFactory;
import java.security.PrivateKey;
import java.security.Signature;
import java.security.spec.PKCS8EncodedKeySpec;
import java.time.Instant;
import java.util.Arrays;
import java.util.Base64;
import java.util.stream.Collectors;

/**
 * Pure JDK RS256 JWT Generator for local practice (no external libraries required).
 * Usage: java tools/GenToken.java <username> <role1,role2>
 */
public class GenToken {
    public static void main(String[] args) throws Exception {
        String username = args.length > 0 ? args[0] : "alice";
        String rolesArg = args.length > 1 ? args[1] : "USER";
        String rolesJson = Arrays.stream(rolesArg.split(","))
                .map(String::trim)
                .filter(s -> !s.isEmpty())
                .map(r -> "\"" + r + "\"")
                .collect(Collectors.joining(","));

        long now = Instant.now().getEpochSecond();
        long exp = now + 3600;

        String headerJson = "{\"alg\":\"RS256\",\"typ\":\"JWT\"}";
        String payloadJson = String.format(
                "{\"sub\":\"%s\",\"roles\":[%s],\"iat\":%d,\"exp\":%d}",
                username, rolesJson, now, exp
        );

        Base64.Encoder b64 = Base64.getUrlEncoder().withoutPadding();
        String signingInput = b64.encodeToString(headerJson.getBytes(StandardCharsets.UTF_8))
                + "."
                + b64.encodeToString(payloadJson.getBytes(StandardCharsets.UTF_8));

        Path keyPath = Path.of("src/test/resources/private.pem");
        if (!Files.exists(keyPath)) {
            keyPath = Path.of("m3/src/test/resources/private.pem");
        }
        String pem = Files.readString(keyPath, StandardCharsets.UTF_8)
                .replace("-----BEGIN PRIVATE KEY-----", "")
                .replace("-----END PRIVATE KEY-----", "")
                .replaceAll("\\s+", "");

        PrivateKey privateKey = KeyFactory.getInstance("RSA")
                .generatePrivate(new PKCS8EncodedKeySpec(Base64.getDecoder().decode(pem)));

        Signature sig = Signature.getInstance("SHA256withRSA");
        sig.initSign(privateKey);
        sig.update(signingInput.getBytes(StandardCharsets.UTF_8));
        String signature = b64.encodeToString(sig.sign());

        System.out.println(signingInput + "." + signature);
    }
}
