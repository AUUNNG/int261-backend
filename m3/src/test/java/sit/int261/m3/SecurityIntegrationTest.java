package sit.int261.m3;

import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.RSASSASigner;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.core.io.ClassPathResource;
import org.springframework.test.web.servlet.MockMvc;

import java.nio.charset.StandardCharsets;
import java.security.KeyFactory;
import java.security.KeyPair;
import java.security.KeyPairGenerator;
import java.security.interfaces.RSAPrivateKey;
import java.security.spec.PKCS8EncodedKeySpec;
import java.time.Instant;
import java.util.Base64;
import java.util.Date;
import java.util.List;
import java.util.Map;

import static org.hamcrest.Matchers.everyItem;
import static org.hamcrest.Matchers.is;
import static org.hamcrest.Matchers.not;
import static org.hamcrest.Matchers.empty;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

@SpringBootTest
@AutoConfigureMockMvc
class SecurityIntegrationTest {

    @Autowired
    private MockMvc mockMvc;

    private RSAPrivateKey loadPrivateKey() throws Exception {
        String pem = new ClassPathResource("private.pem")
                .getContentAsString(StandardCharsets.UTF_8)
                .replace("-----BEGIN PRIVATE KEY-----", "")
                .replace("-----END PRIVATE KEY-----", "")
                .replaceAll("\\s+", "");
        byte[] decoded = Base64.getDecoder().decode(pem);
        return (RSAPrivateKey) KeyFactory.getInstance("RSA")
                .generatePrivate(new PKCS8EncodedKeySpec(decoded));
    }

    private String signClaims(JWTClaimsSet claims, RSAPrivateKey key) throws Exception {
        SignedJWT signedJWT = new SignedJWT(new JWSHeader(JWSAlgorithm.RS256), claims);
        signedJWT.sign(new RSASSASigner(key));
        return signedJWT.serialize();
    }

    private String createToken(String username, List<String> roles) throws Exception {
        Instant now = Instant.now();
        JWTClaimsSet claims = new JWTClaimsSet.Builder()
                .subject(username)
                .issueTime(Date.from(now))
                .expirationTime(Date.from(now.plusSeconds(300)))
                .claim("roles", roles)
                .build();
        return signClaims(claims, loadPrivateKey());
    }

    private String createExpiredToken(String username, List<String> roles) throws Exception {
        Instant now = Instant.now();
        JWTClaimsSet claims = new JWTClaimsSet.Builder()
                .subject(username)
                .issueTime(Date.from(now.minusSeconds(600)))
                .expirationTime(Date.from(now.minusSeconds(60)))
                .claim("roles", roles)
                .build();
        return signClaims(claims, loadPrivateKey());
    }

    private String createTokenWithOtherKey(String username, List<String> roles) throws Exception {
        KeyPairGenerator gen = KeyPairGenerator.getInstance("RSA");
        gen.initialize(2048);
        KeyPair kp = gen.generateKeyPair();
        Instant now = Instant.now();
        JWTClaimsSet claims = new JWTClaimsSet.Builder()
                .subject(username)
                .issueTime(Date.from(now))
                .expirationTime(Date.from(now.plusSeconds(300)))
                .claim("roles", roles)
                .build();
        return signClaims(claims, (RSAPrivateKey) kp.getPrivate());
    }

    private String createSimpleApiStyleToken(String username, List<String> authorityRoles) throws Exception {
        Instant now = Instant.now();
        List<Map<String, String>> authorities = authorityRoles.stream()
                .map(r -> Map.of("role", r))
                .toList();
        JWTClaimsSet claims = new JWTClaimsSet.Builder()
                .subject(username)
                .issueTime(Date.from(now))
                .expirationTime(Date.from(now.plusSeconds(300)))
                .claim("authorities", authorities)
                .build();
        return signClaims(claims, loadPrivateKey());
    }

    private String createCustomerUserToken(String username, int customerNumber) throws Exception {
        Instant now = Instant.now();
        JWTClaimsSet claims = new JWTClaimsSet.Builder()
                .subject(username)
                .issueTime(Date.from(now))
                .expirationTime(Date.from(now.plusSeconds(300)))
                .claim("roles", List.of("USER"))
                .claim("customerNumber", customerNumber)
                .build();
        return signClaims(claims, loadPrivateKey());
    }

    @Test
    void noTokenShouldReturn401Json() throws Exception {
        mockMvc.perform(get("/api/products"))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.status").value(401));
    }

    @Test
    void invalidTokenShouldReturn401Json() throws Exception {
        mockMvc.perform(get("/api/products")
                        .header("Authorization", "Bearer invalid.token.value"))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.status").value(401));
    }

    @Test
    void expiredTokenShouldReturn401Json() throws Exception {
        String token = createExpiredToken("alice", List.of("USER"));
        mockMvc.perform(get("/api/products")
                        .header("Authorization", "Bearer " + token))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.status").value(401));
    }

    @Test
    void tokenSignedWithDifferentKeyShouldReturn401Json() throws Exception {
        String token = createTokenWithOtherKey("boss", List.of("ADMIN"));
        mockMvc.perform(get("/api/products")
                        .header("Authorization", "Bearer " + token))
                .andExpect(status().isUnauthorized())
                .andExpect(jsonPath("$.status").value(401));
    }

    @Test
    void userTokenCanAccessProducts() throws Exception {
        String token = createToken("alice", List.of("USER"));
        mockMvc.perform(get("/api/products?keyword=ford&size=5")
                        .header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.content").isArray())
                .andExpect(jsonPath("$.page.totalElements").isNumber());
    }

    @Test
    void userTokenCannotAccessAdminEndpointReturns403Json() throws Exception {
        String token = createToken("alice", List.of("USER"));
        mockMvc.perform(get("/api/products/admin-only")
                        .header("Authorization", "Bearer " + token))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.status").value(403));
    }

    @Test
    void adminTokenCanAccessAdminEndpoint() throws Exception {
        String token = createToken("boss", List.of("ADMIN"));
        mockMvc.perform(get("/api/products/admin-only")
                        .header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.username").value("boss"));
    }

    @Test
    void simpleApiStyleAuthorityTokenWorksForHasAuthorityAndBlocksAdminOnly() throws Exception {
        String token = createSimpleApiStyleToken("reader", List.of("product:read"));
        mockMvc.perform(get("/api/products/read-authority")
                        .header("Authorization", "Bearer " + token))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.user").value("reader"));

        mockMvc.perform(get("/api/products/admin-only")
                        .header("Authorization", "Bearer " + token))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.status").value(403));
    }

    @Test
    void preAuthorizeManageEndpointEnforcesAdminOrProductWrite() throws Exception {
        String userToken = createToken("alice", List.of("USER"));
        mockMvc.perform(get("/api/products/manage")
                        .header("Authorization", "Bearer " + userToken))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.status").value(403));

        String adminToken = createToken("boss", List.of("ADMIN"));
        mockMvc.perform(get("/api/products/manage")
                        .header("Authorization", "Bearer " + adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.user").value("boss"));

        String writerToken = createSimpleApiStyleToken("writer", List.of("product:write"));
        mockMvc.perform(get("/api/products/manage")
                        .header("Authorization", "Bearer " + writerToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.user").value("writer"));
    }

    @Test
    void ownerEndpointAllowsOwnerAndAdminAndBlocksOtherUsers() throws Exception {
        String aliceToken = createToken("alice", List.of("USER"));
        String bobToken = createToken("bob", List.of("USER"));
        String adminToken = createToken("boss", List.of("ADMIN"));

        mockMvc.perform(get("/api/products/owners/alice")
                        .header("Authorization", "Bearer " + aliceToken))
                .andExpect(status().isOk());

        mockMvc.perform(get("/api/products/owners/alice")
                        .header("Authorization", "Bearer " + bobToken))
                .andExpect(status().isForbidden())
                .andExpect(jsonPath("$.status").value(403));

        mockMvc.perform(get("/api/products/owners/alice")
                        .header("Authorization", "Bearer " + adminToken))
                .andExpect(status().isOk());
    }

    @Test
    void ordersEndpointSupportsJoinStatusDateRangeForAdmin() throws Exception {
        String adminToken = createToken("boss", List.of("ADMIN"));
        mockMvc.perform(get("/api/orders?country=USA&statuses=Shipped&startDate=2003-01-01&endDate=2004-12-31")
                        .header("Authorization", "Bearer " + adminToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.content", not(empty())))
                .andExpect(jsonPath("$.content[*].customer.country", everyItem(is("USA"))))
                .andExpect(jsonPath("$.content[*].status", everyItem(is("Shipped"))));
    }

    @Test
    void ordersEndpointScopesToCustomerNumberForNonAdminUser() throws Exception {
        String userToken = createCustomerUserToken("atelier", 103);
        mockMvc.perform(get("/api/orders")
                        .header("Authorization", "Bearer " + userToken))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.content", not(empty())))
                .andExpect(jsonPath("$.content[*].customer.customerNumber", everyItem(is(103))));
    }

    @Test
    void invalidFilterRangeReturns400Json() throws Exception {
        String token = createToken("alice", List.of("USER"));
        mockMvc.perform(get("/api/products?minPrice=100&maxPrice=10")
                        .header("Authorization", "Bearer " + token))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.status").value(400));
    }
}
