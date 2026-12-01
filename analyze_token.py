import base64
import json
import sys


def decode_b64url(s: str) -> str:
    s = s.replace("-", "+").replace("_", "/")
    s += "=" * ((4 - len(s) % 4) % 4)
    return base64.b64decode(s).decode("utf-8")


def suggest_converter(p: dict) -> str:
    if isinstance(p.get("roles"), list):
        return """// Detected: "roles" as List<String>
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {
        Collection<String> roles = jwt.getClaimAsStringList("roles");
        if (roles == null) return List.of();
        return roles.stream()
                .map(r -> r.startsWith("ROLE_") ? r : "ROLE_" + r)
                .map(SimpleGrantedAuthority::new)
                .map(GrantedAuthority.class::cast)
                .toList();
    });
    return converter;
}"""
    if isinstance(p.get("roles"), str) or isinstance(p.get("role"), str):
        key = "roles" if isinstance(p.get("roles"), str) else "role"
        return f"""// Detected: "{key}" as String
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {{
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {{
        String raw = jwt.getClaimAsString("{key}");
        if (raw == null || raw.isBlank()) return List.of();
        return Arrays.stream(raw.split(","))
                .map(String::trim).filter(s -> !s.isEmpty())
                .map(r -> r.startsWith("ROLE_") ? r : "ROLE_" + r)
                .map(SimpleGrantedAuthority::new)
                .map(GrantedAuthority.class::cast)
                .toList();
    }});
    return converter;
}}"""
    if isinstance(p.get("authorities"), list) and len(p["authorities"]) > 0:
        first = p["authorities"][0]
        if isinstance(first, str):
            return """// Detected: "authorities" as List<String>
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {
        Collection<String> auths = jwt.getClaimAsStringList("authorities");
        if (auths == null) return List.of();
        return auths.stream()
                .map(r -> r.startsWith("ROLE_") ? r : "ROLE_" + r)
                .map(SimpleGrantedAuthority::new)
                .map(GrantedAuthority.class::cast)
                .toList();
    });
    return converter;
}"""
        sub_key = "role" if isinstance(first, dict) and "role" in first else "authority"
        return f"""// Detected: "authorities" as List<Map> (key: "{sub_key}")
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {{
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {{
        List<Map<String, Object>> entries = jwt.getClaim("authorities");
        if (entries == null) return List.of();
        return entries.stream()
                .map(e -> (String) e.get("{sub_key}"))
                .filter(Objects::nonNull)
                .map(r -> r.startsWith("ROLE_") ? r : "ROLE_" + r)
                .map(SimpleGrantedAuthority::new)
                .map(GrantedAuthority.class::cast)
                .toList();
    }});
    return converter;
}}"""
    if "scope" in p or "scp" in p:
        return "// Detected: standard 'scope'/'scp' claim — Spring default works out of the box (prefix: SCOPE_)"
    return "// No standard role/authority claim detected. Keys: " + ", ".join(p.keys())


def main():
    if len(sys.argv) < 2:
        print("Usage: py analyze_token.py <JWT_TOKEN>")
        sys.exit(1)
    raw = sys.argv[1].strip()
    if raw.lower().startswith("bearer "):
        raw = raw[7:].strip()
    parts = raw.split(".")
    if len(parts) < 2:
        print("Error: Invalid JWT format")
        sys.exit(1)

    header = json.loads(decode_b64url(parts[0]))
    payload = json.loads(decode_b64url(parts[1]))

    print("=== 1. JWT HEADER ===")
    print(json.dumps(header, indent=2))
    print("\n=== 2. JWT PAYLOAD ===")
    print(json.dumps(payload, indent=2))
    print("\n=== 3. SUGGESTED jwtAuthenticationConverter() ===")
    print(suggest_converter(payload))


if __name__ == "__main__":
    main()
