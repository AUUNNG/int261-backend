import json
import os
import sys


def analyze(text: str, source_name: str = "public.pem"):
    s = text.strip()
    if s.startswith("http://") or s.startswith("https://"):
        print("// Detected: JWKS URL")
        print("// Put this in application.properties:")
        print(f"spring.security.oauth2.resourceserver.jwt.jwk-set-uri={s}")
        return

    if "BEGIN PUBLIC KEY" in s:
        print("// Detected: PEM Public Key (.pem)")
        print(f"// 1. Save file to src/main/resources/{os.path.basename(source_name)}")
        print("// 2. Put this in application.properties:")
        print(f"spring.security.oauth2.resourceserver.jwt.public-key-location=classpath:{os.path.basename(source_name)}")
        return

    if s.startswith("{"):
        try:
            data = json.loads(s)
            if "keys" in data and isinstance(data["keys"], list) and len(data["keys"]) > 0:
                jwk_str = json.dumps(data["keys"][0]).replace('"', '\\"')
                print("// Detected: JWKS JSON (using first key)")
            else:
                jwk_str = json.dumps(data).replace('"', '\\"')
                print("// Detected: Single JWK JSON")
            print("// Put this @Bean inside SecurityConfig.java:")
            print(f"""@Bean
public JwtDecoder jwtDecoder() throws Exception {{
    String jwkJson = "{jwk_str}";
    RSAPublicKey key = com.nimbusds.jose.jwk.RSAKey.parse(jwkJson).toRSAPublicKey();
    return NimbusJwtDecoder.withPublicKey(key).build();
}}""")
            return
        except json.JSONDecodeError:
            pass

    # Fallback: raw Base64 X.509 public key
    cleaned = "".join(s.split())
    print("// Detected: Raw Base64 Public Key String")
    print("// Put this @Bean inside SecurityConfig.java:")
    print(f"""@Bean
public JwtDecoder jwtDecoder() throws Exception {{
    String base64Key = "{cleaned}";
    byte[] decoded = java.util.Base64.getDecoder().decode(base64Key);
    RSAPublicKey key = (RSAPublicKey) java.security.KeyFactory.getInstance("RSA")
            .generatePublic(new java.security.spec.X509EncodedKeySpec(decoded));
    return NimbusJwtDecoder.withPublicKey(key).build();
}}""")


def main():
    if len(sys.argv) < 2:
        print("Usage: py analyze_key.py <path_to_key_file_or_key_string>")
        sys.exit(1)
    arg = sys.argv[1]
    if os.path.isfile(arg):
        with open(arg, "r", encoding="utf-8") as f:
            analyze(f.read(), arg)
    else:
        analyze(arg)


if __name__ == "__main__":
    main()
