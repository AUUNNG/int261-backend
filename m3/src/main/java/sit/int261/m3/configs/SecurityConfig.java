package sit.int261.m3.configs;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.method.configuration.EnableMethodSecurity;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.core.GrantedAuthority;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationConverter;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.security.web.SecurityFilterChain;
import org.springframework.security.web.access.AccessDeniedHandler;

import java.io.IOException;
import java.util.Arrays;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Configuration
@EnableWebSecurity
@EnableMethodSecurity // เปิดใช้งาน @PreAuthorize บนเมธอดใน Controller/Service
public class SecurityConfig {

    // กำหนดกฎความปลอดภัยทั้งหมด: ปลดล็อก H2 Console, แบ่งสิทธิ์แต่ละ URL, ตั้ง Stateless และเปิดใช้ JWT Resource Server
    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {
        AuthenticationEntryPoint entryPoint = jsonAuthenticationEntryPoint();
        AccessDeniedHandler deniedHandler = jsonAccessDeniedHandler();

        return http
                .headers(headers -> headers.frameOptions(frame -> frame.sameOrigin()))
                .csrf(csrf -> csrf.disable())
                .sessionManagement(session -> session
                        .sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth
                        .requestMatchers("/h2-console/**").permitAll()
                        .requestMatchers(HttpMethod.GET, "/api/products/admin-only").hasRole("ADMIN")
                        .requestMatchers(HttpMethod.GET, "/api/products/read-authority").hasAuthority("product:read")
                        .requestMatchers(HttpMethod.GET, "/api/products/**").authenticated()
                        .requestMatchers(HttpMethod.GET, "/api/orders/**").authenticated()
                        .anyRequest().authenticated())
                .exceptionHandling(ex -> ex
                        .authenticationEntryPoint(entryPoint)
                        .accessDeniedHandler(deniedHandler))
                .oauth2ResourceServer(oauth2 -> oauth2
                        .authenticationEntryPoint(entryPoint)
                        .accessDeniedHandler(deniedHandler)
                        .jwt(jwt -> jwt.jwtAuthenticationConverter(jwtAuthenticationConverter())))
                .build();
    }

    // ส่ง JSON 401 Unauthorized เมื่อไม่มี Token, Token หมดอายุ หรือ Public Key ไม่ตรง
    @Bean
    public AuthenticationEntryPoint jsonAuthenticationEntryPoint() {
        return (request, response, authException) ->
                writeJsonError(request, response, HttpServletResponse.SC_UNAUTHORIZED,
                        "Unauthorized", authException.getMessage());
    }

    // ส่ง JSON 403 Forbidden เมื่อ Token ผ่านแล้ว แต่ Role/Authority ไม่พอเข้า URL นั้น
    @Bean
    public AccessDeniedHandler jsonAccessDeniedHandler() {
        return (request, response, accessDeniedException) ->
                writeJsonError(request, response, HttpServletResponse.SC_FORBIDDEN,
                        "Forbidden", accessDeniedException.getMessage());
    }

    private void writeJsonError(
            HttpServletRequest request,
            HttpServletResponse response,
            int status,
            String error,
            String message) throws IOException {
        response.setStatus(status);
        response.setContentType("application/json;charset=UTF-8");
        String body = String.format(
                "{\"status\":%d,\"error\":\"%s\",\"message\":\"%s\",\"path\":\"%s\"}",
                status,
                escapeJson(error),
                escapeJson(message != null ? message : error),
                escapeJson(request.getRequestURI())
        );
        response.getWriter().write(body);
        response.getWriter().flush();
    }

    private String escapeJson(String value) {
        if (value == null) {
            return "";
        }
        return value
                .replace("\\", "\\\\")
                .replace("\"", "\\\"")
                .replace("\n", "\\n")
                .replace("\r", "\\r")
                .replace("\t", "\\t");
    }

    // ตัวแปลง Claim ใน JWT (รองรับ roles, role, authorities, scope/scp) ให้เป็น GrantedAuthority ของ Spring Security
    @Bean
    public JwtAuthenticationConverter jwtAuthenticationConverter() {
        JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
        converter.setJwtGrantedAuthoritiesConverter(jwt -> {
            Set<GrantedAuthority> authorities = new LinkedHashSet<>();

            extractStringOrList(jwt, "roles").forEach(raw -> addRoleOrAuthority(authorities, raw));
            extractStringOrList(jwt, "role").forEach(raw -> addRoleOrAuthority(authorities, raw));
            extractAuthoritiesClaim(jwt).forEach(raw -> addRoleOrAuthority(authorities, raw));
            extractScopeClaim(jwt, "scope").forEach(s -> authorities.add(new SimpleGrantedAuthority("SCOPE_" + s)));
            extractScopeClaim(jwt, "scp").forEach(s -> authorities.add(new SimpleGrantedAuthority("SCOPE_" + s)));

            return List.copyOf(authorities);
        });
        return converter;
    }

    private void addRoleOrAuthority(Set<GrantedAuthority> target, String raw) {
        if (raw == null || raw.isBlank()) {
            return;
        }
        String trimmed = raw.trim();
        target.add(new SimpleGrantedAuthority(trimmed));
        if (!trimmed.startsWith("ROLE_") && !trimmed.contains(":")) {
            target.add(new SimpleGrantedAuthority("ROLE_" + trimmed));
        }
    }

    private List<String> extractStringOrList(Jwt jwt, String claimName) {
        Object claim = jwt.getClaim(claimName);
        if (claim instanceof String str) {
            return Arrays.stream(str.split(","))
                    .map(String::trim)
                    .filter(s -> !s.isEmpty())
                    .toList();
        }
        if (claim instanceof Collection<?> col) {
            return col.stream()
                    .filter(String.class::isInstance)
                    .map(String.class::cast)
                    .map(String::trim)
                    .filter(s -> !s.isEmpty())
                    .toList();
        }
        return List.of();
    }

    private List<String> extractAuthoritiesClaim(Jwt jwt) {
        Object claim = jwt.getClaim("authorities");
        if (!(claim instanceof Collection<?> entries)) {
            return List.of();
        }
        return entries.stream()
                .map(entry -> {
                    if (entry instanceof String s) {
                        return s;
                    }
                    if (entry instanceof Map<?, ?> map) {
                        Object role = map.get("role");
                        if (role instanceof String rs) {
                            return rs;
                        }
                        Object auth = map.get("authority");
                        if (auth instanceof String as) {
                            return as;
                        }
                    }
                    return null;
                })
                .filter(s -> s != null && !s.isBlank())
                .map(String::trim)
                .toList();
    }

    private List<String> extractScopeClaim(Jwt jwt, String claimName) {
        Object claim = jwt.getClaim(claimName);
        if (claim instanceof String str) {
            return Arrays.stream(str.split("\\s+"))
                    .map(String::trim)
                    .filter(s -> !s.isEmpty())
                    .toList();
        }
        if (claim instanceof Collection<?> col) {
            return col.stream()
                    .filter(String.class::isInstance)
                    .map(String.class::cast)
                    .map(String::trim)
                    .filter(s -> !s.isEmpty())
                    .toList();
        }
        return List.of();
    }

    /*
    // กรณีในห้องสอบอาจารย์ไม่ได้ให้ไฟล์ .pem แต่ให้เป็น Base64 String หรือ JWK JSON:
    // 1) ลบ/comment บรรทัด spring.security.oauth2.resourceserver.jwt.public-key-location ใน application.properties
    // 2) เปิดใช้ @Bean JwtDecoder ด้านล่างนี้แทน
    @Bean
    public org.springframework.security.oauth2.jwt.JwtDecoder jwtDecoder() throws Exception {
        // แบบ Base64 X.509 Public Key:
        String base64Key = "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8A...";
        byte[] decoded = java.util.Base64.getDecoder().decode(base64Key);
        java.security.interfaces.RSAPublicKey key = (java.security.interfaces.RSAPublicKey)
                java.security.KeyFactory.getInstance("RSA")
                        .generatePublic(new java.security.spec.X509EncodedKeySpec(decoded));
        return org.springframework.security.oauth2.jwt.NimbusJwtDecoder.withPublicKey(key).build();

        // แบบ JWK JSON (เช่น {"kty":"RSA","n":"...","e":"AQAB"}):
        // String jwkJson = "{\"kty\":\"RSA\",...}";
        // java.security.interfaces.RSAPublicKey key = com.nimbusds.jose.jwk.RSAKey.parse(jwkJson).toRSAPublicKey();
        // return org.springframework.security.oauth2.jwt.NimbusJwtDecoder.withPublicKey(key).build();
    }
    */
}
