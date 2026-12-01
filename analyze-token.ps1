param(
    [Parameter(Mandatory=$true, Position=0)]
    [string]$Token
)

$raw = $Token.Trim() -replace '^Bearer\s+', ''
$parts = $raw.Split('.')
if ($parts.Length -lt 2) {
    Write-Host "Error: Invalid JWT format" -ForegroundColor Red
    exit 1
}

function Decode-Base64Url([string]$s) {
    $b64 = $s.Replace('-', '+').Replace('_', '/')
    switch ($b64.Length % 4) {
        2 { $b64 += "==" }
        3 { $b64 += "=" }
    }
    return [System.Text.Encoding]::UTF8.GetString([System.Convert]::FromBase64String($b64))
}

$headerJson = Decode-Base64Url $parts[0]
$payloadJson = Decode-Base64Url $parts[1]
$payload = $payloadJson | ConvertFrom-Json

Write-Host "=== 1. JWT HEADER ===" -ForegroundColor Cyan
Write-Host $headerJson
Write-Host ""
Write-Host "=== 2. JWT PAYLOAD ===" -ForegroundColor Cyan
Write-Host ($payload | ConvertTo-Json -Depth 5)
Write-Host ""
Write-Host "=== 3. SUGGESTED jwtAuthenticationConverter() ===" -ForegroundColor Green

$props = $payload.PSObject.Properties.Name

if ($props -contains "roles") {
    $val = $payload.roles
    if ($val -is [System.Array]) {
        Write-Host @"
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
}
"@
    } else {
        Write-Host @"
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {
        String raw = jwt.getClaimAsString("roles");
        if (raw == null || raw.isBlank()) return List.of();
        return Arrays.stream(raw.split(","))
                .map(String::trim)
                .filter(s -> !s.isEmpty())
                .map(r -> r.startsWith("ROLE_") ? r : "ROLE_" + r)
                .map(SimpleGrantedAuthority::new)
                .map(GrantedAuthority.class::cast)
                .toList();
    });
    return converter;
}
"@
    }
}
elseif ($props -contains "role") {
    Write-Host @"
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {
        String role = jwt.getClaimAsString("role");
        if (role == null || role.isBlank()) return List.of();
        String r = role.startsWith("ROLE_") ? role : "ROLE_" + role;
        return List.of(new SimpleGrantedAuthority(r));
    });
    return converter;
}
"@
}
elseif ($props -contains "authorities") {
    $first = $payload.authorities | Select-Object -First 1
    if ($first -is [string]) {
        Write-Host @"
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
}
"@
    } else {
        $keyName = if ($first.PSObject.Properties.Name -contains "role") { "role" } else { "authority" }
        Write-Host @"
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {
        List<Map<String, Object>> entries = jwt.getClaim("authorities");
        if (entries == null) return List.of();
        return entries.stream()
                .map(e -> (String) e.get("$keyName"))
                .filter(Objects::nonNull)
                .map(r -> r.startsWith("ROLE_") ? r : "ROLE_" + r)
                .map(SimpleGrantedAuthority::new)
                .map(GrantedAuthority.class::cast)
                .toList();
    });
    return converter;
}
"@
    }
}
elseif ($props -contains "scope" -or $props -contains "scp") {
    Write-Host "// Token uses standard 'scope'/'scp' claim - Spring's default JwtAuthenticationConverter works out of the box (prefix: SCOPE_)."
}
else {
    Write-Host "// No standard role/authority claim detected. Available claims: $($props -join ', ')"
}
