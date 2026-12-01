#!/usr/bin/env python3
"""Format-agnostic exam inspector & Spring Boot 4.2 Java starter generator (stdlib only).

Usage:
    py inspect_exam.py <file_or_dir> [...] [--gen-java <out_dir>] [--package <base.pkg>] [--out <report.md>]

Supports ANY instructor format:
- Markdown / text specs (.md, .txt)
- Postman Collections (.json) & OpenAPI/Swagger (.json, .yaml, .yml)
- Java Spring / MockMvc / RestAssured / WebTestClient tests & JPA @Entity files (.java)
- JS / TS fetch / axios / supertest scripts (.js, .ts, .mjs, .cjs)
- HTTP / REST / Bruno / curl files (.http, .rest, .bru, .sh, .ps1)
- Python test scripts (.py)
- PEM public keys / JWKs / Spring application.properties (.pem, .pub, .jwk, .properties)
"""
from __future__ import annotations

import argparse
import ast
import base64
import json
import os
import re
import sys
import time
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.parse import parse_qsl, urlsplit

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SKIP_DIRS = {
    ".git",
    ".idea",
    ".mvn",
    "target",
    "node_modules",
    "__pycache__",
    ".agents",
    "bin",
    "build",
    "dist",
}
TEXT_EXTS = {
    ".java",
    ".kt",
    ".js",
    ".ts",
    ".mjs",
    ".cjs",
    ".py",
    ".json",
    ".yaml",
    ".yml",
    ".http",
    ".rest",
    ".bru",
    ".sh",
    ".ps1",
    ".md",
    ".txt",
    ".pem",
    ".pub",
    ".jwk",
    ".properties",
}
MAX_FILE_BYTES = 2 * 1024 * 1024

HTTP_METHODS = {"GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"}
PAGINATION_PARAMS = {"page", "size", "sort", "direction", "sortby", "orderby"}

JWT_RE = re.compile(
    r"(?<![A-Za-z0-9_-])(eyJ[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]{4,}\.[A-Za-z0-9_-]*)(?![A-Za-z0-9_-])"
)
PEM_RE = re.compile(
    r"-----BEGIN (?:RSA )?PUBLIC KEY-----[\s\S]{16,}?-----END (?:RSA )?PUBLIC KEY-----"
)
JWKS_URL_RE = re.compile(
    r"https?://[^\s'\"`<>()\[\]{}]+(?:\.well-known/jwks\.json|/jwks(?:\.json)?)"
)
IDENT_KEY_RE = re.compile(r"^[a-z][A-Za-z0-9_]*$")
UPPER_SNAKE_RE = re.compile(r"\b([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+)\b")
ROLE_LIKE_PREFIXES = ("ROLE_", "SCOPE_", "PERM_")

NON_ERROR_TOKENS = {
    # Config / env / DB / SQL / HTTP generic constants
    "BASE_URL",
    "API_PREFIX",
    "SERVER_PORT",
    "DB_URL",
    "DB_USER",
    "DB_PASSWORD",
    "DB_NAME",
    "CONTENT_TYPE",
    "APPLICATION_JSON",
    "UTF_8",
    "ACCESS_TOKEN",
    "REFRESH_TOKEN",
    "TOKEN_TYPE",
    "HTTP_STATUS",
    "AUTHORIZATION_HEADER",
    "BEARER_TOKEN",
    "PUBLIC_KEY",
    "PRIVATE_KEY",
    "VIA_DTO",
    "ONE_TO_MANY",
    "MANY_TO_ONE",
    "ONE_TO_ONE",
    "MANY_TO_MANY",
    "FETCH_TYPE",
    "CASCADE_TYPE",
    "GENERATION_TYPE",
    "SESSION_CREATION_POLICY",
    "ON_DELETE",
    "ON_UPDATE",
    "SET_NULL",
    "NO_ACTION",
    "NOT_NULL",
    "AUTO_INCREMENT",
    "PRIMARY_KEY",
    "FOREIGN_KEY",
    "SPRING_BOOT",
    "SPRING_DATA",
    "SPRING_SECURITY",
    "DATA_JPA",
    "EXPECTED_PRODUCTS",
    "EXPECTED_BRANDS",
    "PRODUCT_KEYS",
    "BRAND_KEYS",
    "TRACKED_IDS",
    "ATTEMPTED_SKUS",
    "BASELINE_IDS",
    "TEST_CASES",
    "LAST_REQUEST",
    "NOT_RUN",
    "ADMIN_TOKEN",
    "USER_TOKEN",
    "EXPIRED_TOKEN",
    "INVALID_TOKEN",
}
SINGLE_ERROR_WORDS = {
    "UNAUTHORIZED",
    "FORBIDDEN",
    "NOT_FOUND",
    "BAD_REQUEST",
    "CONFLICT",
}
IGNORE_HOST_DOMAINS = (
    "rfc-editor.org",
    "docs.spring.io",
    "github.com",
    "w3.org",
    "ietf.org",
    "example.com",
    "swagger.io",
    "schema.org",
    "json-schema.org",
)


def decode_b64url_json(segment: str) -> dict[str, Any] | None:
    try:
        padded = segment + "=" * ((4 - len(segment) % 4) % 4)
        raw = base64.urlsafe_b64decode(padded.encode("ascii"))
        data = json.loads(raw.decode("utf-8"))
        return data if isinstance(data, dict) else None
    except Exception:
        return None


def is_generated_report(path: Path) -> bool:
    lower = path.name.lower()
    if lower == "package-lock.json":
        return True
    if lower.endswith(".json") and ("summary" in lower or "report" in lower):
        return True
    if lower.endswith(".html") and "report" in lower:
        return True
    return False


def collect_files(inputs: list[str]) -> list[Path]:
    files: list[Path] = []
    seen: set[Path] = set()
    for raw in inputs:
        p = Path(raw)
        if not p.exists():
            print(f"[WARN] Path not found: {raw}", file=sys.stderr)
            continue
        if p.is_file():
            rp = p.resolve()
            if rp not in seen and p.stat().st_size <= MAX_FILE_BYTES:
                seen.add(rp)
                files.append(p)
        elif p.is_dir():
            for root, dirs, names in os.walk(p):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
                for name in sorted(names):
                    fp = Path(root) / name
                    if fp.suffix.lower() not in TEXT_EXTS:
                        continue
                    if is_generated_report(fp):
                        continue
                    try:
                        if fp.stat().st_size > MAX_FILE_BYTES:
                            continue
                    except OSError:
                        continue
                    rp = fp.resolve()
                    if rp not in seen:
                        seen.add(rp)
                        files.append(fp)
    return files


def rel_display(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(Path.cwd().resolve())).replace("\\", "/")
    except Exception:
        return str(path).replace("\\", "/")


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="replace")


def is_valid_error_code(token: str, line_ctx: str = "") -> bool:
    if not token or len(token) < 4:
        return False
    if token in NON_ERROR_TOKENS:
        return False
    if any(token.startswith(p) for p in ROLE_LIKE_PREFIXES):
        return False
    if token.startswith("EXPECTED_"):
        return False
    if re.fullmatch(r"[A-Z]+_[0-9]+", token):
        return False
    lower_line = line_ctx.lower()
    if "${" + token in line_ctx or f"environ.get('{token}'" in line_ctx or f'environ.get("{token}"' in line_ctx:
        return False
    # Ignore Java enum / SQL / JPA / Hibernate identifiers
    if f".{token}" in line_ctx and not any(k in lower_line for k in ("code", "error", "status")):
        return False
    if re.match(r"^[A-Z]+_MODE$", token) or token.endswith("_TYPE") and "UNSUPPORTED_MEDIA_TYPE" != token:
        if "error" not in lower_line and "code" not in lower_line:
            return False
    return True


def _add_error_code(store: dict[str, list[str]], code: str, ctx: str) -> None:
    if is_valid_error_code(code, ctx):
        if len(store[code]) < 3 and ctx.strip() not in store[code]:
            store[code].append(ctx.strip()[:100])


# ---------------------------------------------------------------------------
# JWT Scanner & JwtAuthenticationConverter Generator
# ---------------------------------------------------------------------------

def infer_converter_analysis(claim_samples: list[dict[str, Any]]) -> dict[str, Any]:
    """Inspect decoded JWT claims and produce converter strategy + snippets."""
    snippets: list[str] = []
    seen_shapes: set[str] = set()
    detected_claims: list[dict[str, Any]] = []

    def mapping_comment_and_ops(has_colon: bool, all_prefixed: bool) -> tuple[str, str]:
        if has_colon:
            return (
                "// Permission-style values (contains ':' e.g. product:read) -> do NOT prepend ROLE_; use .hasAuthority(...)",
                ".map(SimpleGrantedAuthority::new)",
            )
        if all_prefixed:
            return (
                "// Values already include 'ROLE_' prefix -> keep as-is",
                '.map(r -> r.startsWith("ROLE_") ? r : "ROLE_" + r)\n                .map(SimpleGrantedAuthority::new)',
            )
        return (
            "// Plain role names -> prepend 'ROLE_' for .hasRole(...) compatibility",
            '.map(r -> r.startsWith("ROLE_") ? r : "ROLE_" + r)\n                .map(SimpleGrantedAuthority::new)',
        )

    for payload in claim_samples:
        if "roles" in payload:
            val = payload["roles"]
            if isinstance(val, list):
                strs = [str(x) for x in val]
                has_colon = any(":" in s for s in strs)
                all_pref = bool(strs) and all(s.startswith("ROLE_") for s in strs)
                sig = f"roles:list:{has_colon}"
                if sig not in seen_shapes:
                    seen_shapes.add(sig)
                    detected_claims.append({"claim": "roles", "kind": "list", "has_colon": has_colon, "samples": strs})
                    note, ops = mapping_comment_and_ops(has_colon, all_pref)
                    snippets.append(
                        f"""{note}
// Detected claim: "roles" as List<String> (e.g. {json.dumps(strs[:4], ensure_ascii=False)})
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {{
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {{
        Collection<String> roles = jwt.getClaimAsStringList("roles");
        if (roles == null) return List.of();
        return roles.stream()
                {ops}
                .map(GrantedAuthority.class::cast)
                .toList();
    }});
    return converter;
}}"""
                    )
            elif isinstance(val, str):
                has_colon = ":" in val
                all_pref = val.strip().startswith("ROLE_")
                sig = f"roles:str:{has_colon}"
                if sig not in seen_shapes:
                    seen_shapes.add(sig)
                    detected_claims.append({"claim": "roles", "kind": "str", "has_colon": has_colon, "samples": [val]})
                    note, ops = mapping_comment_and_ops(has_colon, all_pref)
                    snippets.append(
                        f"""{note}
// Detected claim: "roles" as String (e.g. {json.dumps(val, ensure_ascii=False)})
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {{
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {{
        String raw = jwt.getClaimAsString("roles");
        if (raw == null || raw.isBlank()) return List.of();
        return Arrays.stream(raw.split("[,\\\\s]+"))
                .map(String::trim).filter(s -> !s.isEmpty())
                {ops}
                .map(GrantedAuthority.class::cast)
                .toList();
    }});
    return converter;
}}"""
                    )

        if "role" in payload:
            val = payload["role"]
            strs = [str(x) for x in val] if isinstance(val, list) else [str(val)]
            has_colon = any(":" in s for s in strs)
            all_pref = bool(strs) and all(s.startswith("ROLE_") for s in strs)
            sig = f"role:{type(val).__name__}:{has_colon}"
            if sig not in seen_shapes:
                seen_shapes.add(sig)
                detected_claims.append({"claim": "role", "kind": "str", "has_colon": has_colon, "samples": strs})
                note, ops = mapping_comment_and_ops(has_colon, all_pref)
                snippets.append(
                    f"""{note}
// Detected claim: "role" (e.g. {json.dumps(val, ensure_ascii=False)})
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {{
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {{
        String raw = jwt.getClaimAsString("role");
        if (raw == null || raw.isBlank()) return List.of();
        return Arrays.stream(raw.split("[,\\\\s]+"))
                .map(String::trim).filter(s -> !s.isEmpty())
                {ops}
                .map(GrantedAuthority.class::cast)
                .toList();
    }});
    return converter;
}}"""
                )

        if "authorities" in payload and isinstance(payload["authorities"], list):
            entries = payload["authorities"]
            if entries and isinstance(entries[0], dict):
                sub_key = "role" if "role" in entries[0] else ("authority" if "authority" in entries[0] else next(iter(entries[0].keys()), "authority"))
                vals = [str(e.get(sub_key, "")) for e in entries if isinstance(e, dict)]
                has_colon = any(":" in v for v in vals)
                all_pref = bool(vals) and all(v.startswith("ROLE_") for v in vals)
                sig = f"authorities:map:{sub_key}:{has_colon}"
                if sig not in seen_shapes:
                    seen_shapes.add(sig)
                    detected_claims.append({"claim": "authorities", "kind": f"map:{sub_key}", "has_colon": has_colon, "samples": vals})
                    note, ops = mapping_comment_and_ops(has_colon, all_pref)
                    snippets.append(
                        f"""{note}
// Detected claim: "authorities" as List<Map> with key "{sub_key}"
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {{
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {{
        List<Map<String, Object>> entries = jwt.getClaim("authorities");
        if (entries == null) return List.of();
        return entries.stream()
                .map(e -> (String) e.get("{sub_key}"))
                .filter(Objects::nonNull)
                {ops}
                .map(GrantedAuthority.class::cast)
                .toList();
    }});
    return converter;
}}"""
                    )
            else:
                strs = [str(x) for x in entries]
                has_colon = any(":" in s for s in strs)
                all_pref = bool(strs) and all(s.startswith("ROLE_") for s in strs)
                sig = f"authorities:list:{has_colon}"
                if sig not in seen_shapes:
                    seen_shapes.add(sig)
                    detected_claims.append({"claim": "authorities", "kind": "list", "has_colon": has_colon, "samples": strs})
                    note, ops = mapping_comment_and_ops(has_colon, all_pref)
                    snippets.append(
                        f"""{note}
// Detected claim: "authorities" as List<String> (e.g. {json.dumps(strs[:4], ensure_ascii=False)})
@Bean
public JwtAuthenticationConverter jwtAuthenticationConverter() {{
    JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
    converter.setJwtGrantedAuthoritiesConverter(jwt -> {{
        Collection<String> auths = jwt.getClaimAsStringList("authorities");
        if (auths == null) return List.of();
        return auths.stream()
                {ops}
                .map(GrantedAuthority.class::cast)
                .toList();
    }});
    return converter;
}}"""
                    )

        for sc_key in ("scope", "scp"):
            if sc_key in payload and f"scope:{sc_key}" not in seen_shapes:
                seen_shapes.add(f"scope:{sc_key}")
                val = payload[sc_key]
                detected_claims.append({"claim": sc_key, "kind": "scope", "has_colon": False, "samples": [val]})
                snippets.append(
                    f"""// Detected standard '{sc_key}' claim: {json.dumps(val, ensure_ascii=False)}
// Spring default converter prefixes with 'SCOPE_' -> use .hasAuthority("SCOPE_...")"""
                )

    return {"snippets": snippets, "claims": detected_claims}


def scan_jwts(file_texts: dict[str, str]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    tokens_by_raw: dict[str, dict[str, Any]] = {}
    dynamic_dicts: list[dict[str, Any]] = []
    now = time.time()

    for fpath, text in file_texts.items():
        lines = text.splitlines()
        for line_no, line in enumerate(lines, start=1):
            for match in JWT_RE.finditer(line):
                raw = match.group(1)
                parts = raw.split(".")
                if len(parts) != 3:
                    continue
                header = decode_b64url_json(parts[0])
                payload = decode_b64url_json(parts[1])
                if header is None or payload is None:
                    continue
                if raw not in tokens_by_raw:
                    exp = payload.get("exp")
                    exp_info = None
                    if isinstance(exp, (int, float)) and not isinstance(exp, bool):
                        dt = datetime.fromtimestamp(exp, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
                        status = "EXPIRED" if exp < now else "VALID"
                        exp_info = f"{status} ({dt})"
                    var_match = re.match(
                        r'^\s*(?:public|private|protected|static|final|const|let|var|export|String)?\s*(?:String\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=',
                        line,
                    )
                    tokens_by_raw[raw] = {
                        "token": raw,
                        "header": header,
                        "payload": payload,
                        "exp_info": exp_info,
                        "var_names": {var_match.group(1)} if var_match else set(),
                        "locations": [(fpath, line_no, line.strip()[:120])],
                    }
                else:
                    tokens_by_raw[raw]["locations"].append((fpath, line_no, line.strip()[:120]))

        if fpath.endswith(".py"):
            try:
                tree = ast.parse(text)
            except SyntaxError:
                tree = None
            if tree is not None:
                for node in ast.walk(tree):
                    d = _extract_literalish_dict(node)
                    if d and "sub" in d and any(k in d for k in ("roles", "role", "authorities", "scope", "scp", "exp")):
                        dynamic_dicts.append({"file": fpath, "line": getattr(node, "lineno", 0), "payload": d})

    return list(tokens_by_raw.values()), dynamic_dicts


def _safe_eval_simple(node: ast.AST) -> Any:
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
        return [_safe_eval_simple(e) for e in node.elts]
    if isinstance(node, ast.Dict):
        out = {}
        for k, v in zip(node.keys, node.values):
            if isinstance(k, ast.Constant) and isinstance(k.value, str):
                out[k.value] = _safe_eval_simple(v)
        return out
    if isinstance(node, ast.Name):
        return f"<{node.id}>"
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "dict":
        out = {}
        for kw in node.keywords:
            if kw.arg:
                out[kw.arg] = _safe_eval_simple(kw.value)
        return out
    return "<expr>"


def _extract_literalish_dict(node: ast.AST) -> dict[str, Any] | None:
    if isinstance(node, ast.Dict):
        out = {}
        for k, v in zip(node.keys, node.values):
            if isinstance(k, ast.Constant) and isinstance(k.value, str):
                out[k.value] = _safe_eval_simple(v)
        return out if out else None
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "dict":
        out = {}
        for kw in node.keywords:
            if kw.arg:
                out[kw.arg] = _safe_eval_simple(kw.value)
        return out if out else None
    return None


# ---------------------------------------------------------------------------
# Public Key / JWKS Scanner
# ---------------------------------------------------------------------------

def scan_keys(file_texts: dict[str, str]) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for fpath, text in file_texts.items():
        for m in PEM_RE.finditer(text):
            pem = m.group(0).strip()
            line_no = text[: m.start()].count("\n") + 1
            if ("PEM", pem[:60]) not in seen:
                seen.add(("PEM", pem[:60]))
                fname = Path(fpath).name
                loc_val = f"classpath:{fname}" if fpath.endswith((".pem", ".pub")) else "classpath:public.pem"
                findings.append(
                    {
                        "kind": "PEM Public Key",
                        "file": fpath,
                        "line": line_no,
                        "preview": pem.splitlines()[0] + " ... " + pem.splitlines()[-1],
                        "config": f"spring.security.oauth2.resourceserver.jwt.public-key-location={loc_val}",
                        "prop_key": "public-key-location",
                        "prop_val": loc_val,
                        "raw": pem,
                    }
                )

        for m in JWKS_URL_RE.finditer(text):
            url = m.group(0).rstrip(".,;:")
            line_no = text[: m.start()].count("\n") + 1
            if ("JWKS_URL", url) not in seen:
                seen.add(("JWKS_URL", url))
                findings.append(
                    {
                        "kind": "JWKS URI",
                        "file": fpath,
                        "line": line_no,
                        "preview": url,
                        "config": f"spring.security.oauth2.resourceserver.jwt.jwk-set-uri={url}",
                        "prop_key": "jwk-set-uri",
                        "prop_val": url,
                    }
                )

        if '"kty"' in text:
            for m in re.finditer(r"\{[^{}]{0,2000}\"kty\"\s*:\s*\"RSA\"[^{}]{0,2000}\}", text):
                snippet = m.group(0)
                line_no = text[: m.start()].count("\n") + 1
                try:
                    obj = json.loads(snippet)
                except Exception:
                    obj = None
                if ("JWK", snippet[:60]) not in seen:
                    seen.add(("JWK", snippet[:60]))
                    findings.append(
                        {
                            "kind": "RSA JWK JSON",
                            "file": fpath,
                            "line": line_no,
                            "preview": f"kty=RSA, kid={obj.get('kid') if isinstance(obj, dict) else '?'}",
                            "config": '@Bean JwtDecoder: RSAKey.parse(jwkJson).toRSAPublicKey()',
                            "jwk_json": json.dumps(obj) if isinstance(obj, dict) else snippet,
                        }
                    )

        if fpath.endswith((".properties", ".yml", ".yaml")):
            for line_no, line in enumerate(text.splitlines(), start=1):
                if "public-key-location" in line or "jwk-set-uri" in line:
                    s = line.strip()
                    if ("PROP", s) not in seen:
                        seen.add(("PROP", s))
                        findings.append(
                            {
                                "kind": "Spring JWT Property",
                                "file": fpath,
                                "line": line_no,
                                "preview": s,
                                "config": s,
                            }
                        )
    return findings


# ---------------------------------------------------------------------------
# Path Normalization & Query Helpers
# ---------------------------------------------------------------------------

def normalize_url_and_params(
    raw_target: str, prefixes_to_strip: list[str] | None = None
) -> tuple[str, list[tuple[str, str]]]:
    s = raw_target.strip().strip("`'\"")
    if s.startswith(("http://", "https://")):
        parsed = urlsplit(s)
        path = parsed.path or "/"
        query_raw = parsed.query
    else:
        path, _, query_raw = s.partition("?")

    path = re.sub(r"^\{[A-Za-z_][A-Za-z0-9_]*\}", "", path)
    path = re.sub(r"^\$\{[A-Za-z_][A-Za-z0-9_]*\}", "", path)
    if prefixes_to_strip:
        for pref in sorted(prefixes_to_strip, key=len, reverse=True):
            if pref and path.startswith(pref + "/"):
                path = path[len(pref) :]
                break
            if pref and path == pref:
                path = "/"
                break

    if not path.startswith("/"):
        if "/" in path:
            path = "/" + path.split("/", 1)[1]
        else:
            path = "/" + path

    if len(path) > 1 and path.endswith("/"):
        path = path[:-1]

    segments = []
    for seg in path.split("/"):
        if not seg:
            continue
        if seg.isdigit() or (seg.startswith("-") and seg[1:].isdigit()):
            segments.append("{id}")
        elif re.fullmatch(r"\{.*(?:id|Id|ident).*\}", seg) or re.fullmatch(r"\$\{.*(?:id|Id|ident).*\}", seg):
            segments.append("{id}")
        else:
            segments.append(seg)
    norm_path = "/" + "/".join(segments)

    params: list[tuple[str, str]] = []
    if query_raw:
        for k, v in parse_qsl(query_raw, keep_blank_values=True):
            if k and re.match(r"^[A-Za-z_][A-Za-z0-9_.]*$", k):
                params.append((k, v))
    return norm_path, params


# ---------------------------------------------------------------------------
# Java Source (@Entity / @SpringBootApplication) & Java Test Scanner
# ---------------------------------------------------------------------------

def scan_java_file(fpath: str, text: str) -> dict[str, Any]:
    """Extract JPA Entities, Boot base package, and MockMvc/RestAssured/WebTestClient assertions."""
    result: dict[str, Any] = {
        "boot_package": None,
        "entity": None,
        "calls": [],
        "dto_sets": [],
        "error_codes": defaultdict(list),
        "pagination_clues": set(),
    }

    pkg_m = re.search(r"^\s*package\s+([\w.]+)\s*;", text, re.MULTILINE)
    pkg = pkg_m.group(1) if pkg_m else None

    if "@SpringBootApplication" in text and pkg:
        result["boot_package"] = pkg

    # JPA @Entity extraction
    if "@Entity" in text:
        cls_m = re.search(r"public\s+class\s+([A-Za-z_]\w*)", text)
        if cls_m:
            cls_name = cls_m.group(1)
            fields: list[dict[str, Any]] = []
            pending_annos: list[str] = []
            for raw_line in text.splitlines():
                s = raw_line.strip()
                if s.startswith("@"):
                    pending_annos.append(s)
                    continue
                if s.startswith("//") or s.startswith("/*") or not s:
                    continue
                fm = re.match(r"^(?:private|protected)\s+(?!static\b)(?!final\b)([\w<>?,\s]+?)\s+([A-Za-z_]\w*)\s*(?:=|;)", s)
                if fm:
                    ftype = re.sub(r"\s+", "", fm.group(1))
                    fname = fm.group(2)
                    anno_blob = " ".join(pending_annos)
                    pending_annos.clear()
                    if "@Transient" in anno_blob:
                        continue
                    rel_kind = None
                    for rk in ("ManyToOne", "OneToOne", "OneToMany", "ManyToMany"):
                        if f"@{rk}" in anno_blob:
                            rel_kind = rk
                            break
                    fields.append(
                        {
                            "type": ftype,
                            "name": fname,
                            "is_id": "@Id" in anno_blob or fname == "id",
                            "relation": rel_kind,
                        }
                    )
                elif any(ch in s for ch in ("{", "}", "(", ")")) and not s.startswith("@"):
                    pending_annos.clear()
            result["entity"] = {"name": cls_name, "package": pkg, "file": fpath, "fields": fields}

    # Java Test scanner (JUnit / MockMvc / RestAssured / WebTestClient)
    is_test = any(tok in text for tok in ("@Test", "MockMvc", "MockMvcRequestBuilders", "RestAssured", "WebTestClient", "TestRestTemplate"))
    if is_test:
        # Collapse multi-line statements by ';'
        no_comments = re.sub(r"//[^\n]*", "", text)
        statements = no_comments.split(";")
        for stmt_raw in statements:
            stmt = " ".join(stmt_raw.split())
            if not stmt:
                continue
            # Look for get("/..."), post("/..."), etc. or .uri("/...")
            method = None
            raw_path = None
            m_req = re.search(
                r"\b(?:MockMvcRequestBuilders\.)?(get|post|put|patch|delete)\(\s*\"([^\"]+)\"",
                stmt,
                re.IGNORECASE,
            )
            if m_req:
                method = m_req.group(1).upper()
                raw_path = m_req.group(2)
            else:
                m_uri = re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\b[^\n]{0,80}?\.uri\(\s*\"([^\"]+)\"", stmt, re.IGNORECASE)
                if not m_uri:
                    m_uri = re.search(r"\.method\(\s*HttpMethod\.(GET|POST|PUT|PATCH|DELETE)\s*\)[^\n]{0,80}?\.uri\(\s*\"([^\"]+)\"", stmt)
                if m_uri:
                    method = m_uri.group(1).upper()
                    raw_path = m_uri.group(2)
                else:
                    m_ra = re.search(r"\.request\(\s*\"(GET|POST|PUT|PATCH|DELETE)\"\s*,\s*\"([^\"]+)\"", stmt, re.IGNORECASE)
                    if m_ra:
                        method = m_ra.group(1).upper()
                        raw_path = m_ra.group(2)

            if not (method and raw_path):
                continue

            # Collect .param("k", "v") / .queryParam("k", "v")
            extra_params: list[str] = []
            for pm in re.finditer(r"\.(?:param|queryParam)\(\s*\"([A-Za-z_][A-Za-z0-9_]*)\"\s*,\s*\"([^\"]*)\"", stmt):
                extra_params.append(f"{pm.group(1)}={pm.group(2)}")
            if extra_params:
                sep = "&" if "?" in raw_path else "?"
                raw_path = raw_path + sep + "&".join(extra_params)

            # Detect auth header / token hint
            auth_hint = ""
            m_hdr = re.search(r"\.header\(\s*\"Authorization\"\s*,\s*([^)]+)\)", stmt, re.IGNORECASE)
            if m_hdr:
                expr = m_hdr.group(1)
                if "admin" in expr.lower():
                    auth_hint = "ADMIN token"
                elif "user" in expr.lower():
                    auth_hint = "USER token"
                elif "expir" in expr.lower():
                    auth_hint = "EXPIRED token"
                else:
                    auth_hint = f"Authorization ({expr[:28]})"

            # Detect expected status
            exp_status = _extract_java_expected_status(stmt)

            result["calls"].append(
                {
                    "method": method,
                    "raw_path": raw_path,
                    "status": exp_status,
                    "error_code": None,
                    "auth": auth_hint,
                    "fn": "MockMvc/Test",
                    "file": fpath,
                    "line": 0,
                }
            )

            # Check jsonPath clues in this statement
            jpaths = re.findall(r'jsonPath\(\s*"\$\.([A-Za-z0-9_.\[\]]+)"', stmt)
            if jpaths:
                root_keys = sorted({jp.split(".")[0].split("[")[0] for jp in jpaths if IDENT_KEY_RE.match(jp.split(".")[0].split("[")[0])})
                if len(root_keys) >= 2:
                    result["dto_sets"].append({"name": "JsonPath assertions", "fields": root_keys, "file": fpath, "line": 0})
                if any(jp.startswith("page.") for jp in jpaths) or ("content" in root_keys and "page" in root_keys):
                    result["pagination_clues"].add("VIA_DTO_NESTED_PAGE")
                for cm in re.finditer(r'jsonPath\(\s*"\$\.(?:code|error)"\s*\)\s*\.value\(\s*"([^"]+)"', stmt):
                    _add_error_code(result["error_codes"], cm.group(1), stmt[:100])

        # Also check pagination & error codes anywhere in test file
        if re.search(r'jsonPath\(\s*"\$\.page\.(?:totalElements|size|number)"', text):
            result["pagination_clues"].add("VIA_DTO_NESTED_PAGE")

    return result


def _extract_java_expected_status(stmt: str) -> int | None:
    mapping = {
        "isOk": 200,
        "isCreated": 201,
        "isNoContent": 204,
        "isBadRequest": 400,
        "isUnauthorized": 401,
        "isForbidden": 403,
        "isNotFound": 404,
        "isConflict": 409,
    }
    for k, code in mapping.items():
        if f"{k}()" in stmt:
            return code
    m = re.search(r"(?:status\(\)\.is|statusCode|hasStatus)\(\s*(\d{3})\s*\)", stmt)
    if m:
        return int(m.group(1))
    return None


# ---------------------------------------------------------------------------
# OpenAPI / Swagger (JSON & YAML) & Postman Collectors
# ---------------------------------------------------------------------------

def scan_openapi_json(fpath: str, data: dict[str, Any]) -> dict[str, Any] | None:
    if ("openapi" not in data and "swagger" not in data) or not isinstance(data.get("paths"), dict):
        return None
    calls: list[dict[str, Any]] = []
    dto_sets: list[dict[str, Any]] = []
    prefixes: set[str] = set()
    base_urls: set[str] = set()
    pagination_clues: set[str] = set()

    for srv in data.get("servers") or []:
        if isinstance(srv, dict) and isinstance(srv.get("url"), str):
            u = srv["url"].strip()
            if u.startswith(("http://", "https://")):
                sp = urlsplit(u)
                base_urls.add(f"{sp.scheme}://{sp.netloc}")
                if sp.path and sp.path != "/":
                    prefixes.add(sp.path.rstrip("/"))
            elif u.startswith("/"):
                prefixes.add(u.rstrip("/"))
    if isinstance(data.get("basePath"), str):
        prefixes.add(data["basePath"].rstrip("/"))

    for raw_path, path_item in data["paths"].items():
        if not isinstance(path_item, dict):
            continue
        shared_params = [p for p in (path_item.get("parameters") or []) if isinstance(p, dict)]
        for method_key, op in path_item.items():
            if method_key.upper() not in HTTP_METHODS or not isinstance(op, dict):
                continue
            method = method_key.upper()
            qparams = []
            for prm in shared_params + [p for p in (op.get("parameters") or []) if isinstance(p, dict)]:
                if prm.get("in") == "query" and isinstance(prm.get("name"), str):
                    ex = prm.get("example", (prm.get("schema") or {}).get("example", ""))
                    qparams.append(f"{prm['name']}={ex}")
            target = raw_path + (("?" + "&".join(qparams)) if qparams else "")
            has_sec = bool(op.get("security") or data.get("security"))
            auth_hint = "Bearer/Security required" if has_sec else ""
            responses = op.get("responses") or {}
            statuses = [int(k) for k in responses.keys() if str(k).isdigit()] or [None]
            for st in statuses:
                calls.append(
                    {
                        "method": method,
                        "raw_path": target,
                        "status": st,
                        "error_code": None,
                        "auth": auth_hint if st in (None, 200, 201, 204) and has_sec else ("No/Invalid token" if st == 401 else ("Insufficient role" if st == 403 else "")),
                        "fn": op.get("operationId") or "OpenAPI",
                        "file": fpath,
                        "line": 0,
                    }
                )

    schemas = (data.get("components") or {}).get("schemas") or data.get("definitions") or {}
    if isinstance(schemas, dict):
        for sname, sdef in schemas.items():
            if isinstance(sdef, dict) and isinstance(sdef.get("properties"), dict):
                props = list(sdef["properties"].keys())
                if len(props) >= 2:
                    dto_sets.append({"name": sname, "fields": props, "file": fpath, "line": 0})
                    if "content" in props and "page" in props:
                        pagination_clues.add("VIA_DTO_NESTED_PAGE")

    return {"calls": calls, "dto_sets": dto_sets, "prefixes": prefixes, "base_urls": base_urls, "pagination_clues": pagination_clues}


def scan_openapi_yaml(fpath: str, text: str) -> dict[str, Any] | None:
    if not re.search(r"^\s*(?:openapi|swagger)\s*:", text, re.MULTILINE) or "paths:" not in text:
        return None
    calls: list[dict[str, Any]] = []
    prefixes: set[str] = set()
    base_urls: set[str] = set()
    pagination_clues: set[str] = set()

    in_paths = False
    cur_path = ""
    cur_method = ""
    pending_param_name = ""
    pending_qparams: list[str] = []

    for line_no, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        if indent == 0:
            in_paths = stripped == "paths:"
            cur_path = ""
            cur_method = ""
            continue
        if "- url:" in stripped and not in_paths:
            u = stripped.split(":", 1)[1].strip().strip("'\"")
            if u.startswith(("http://", "https://")):
                sp = urlsplit(u)
                base_urls.add(f"{sp.scheme}://{sp.netloc}")
                if sp.path and sp.path != "/":
                    prefixes.add(sp.path.rstrip("/"))
        if in_paths:
            m_path = re.match(r"^\s{1,4}(/[^:\s'\"]+|['\"]/[^'\"]+['\"])\s*:", line)
            if m_path:
                cur_path = m_path.group(1).strip("'\"")
                cur_method = ""
                pending_qparams = []
                continue
            m_method = re.match(r"^\s{3,8}(get|post|put|patch|delete)\s*:", line, re.IGNORECASE)
            if m_method and cur_path:
                cur_method = m_method.group(1).upper()
                calls.append({"method": cur_method, "raw_path": cur_path, "status": None, "error_code": None, "auth": "", "fn": "OpenAPI YAML", "file": fpath, "line": line_no})
                continue
            if cur_method:
                m_pname = re.match(r"^\s*-?\s*name\s*:\s*([A-Za-z_][A-Za-z0-9_]*)", line)
                if m_pname:
                    pending_param_name = m_pname.group(1)
                if re.match(r"^\s*in\s*:\s*query\b", line) and pending_param_name:
                    calls.append({"method": cur_method, "raw_path": f"{cur_path}?{pending_param_name}=", "status": None, "error_code": None, "auth": "", "fn": "OpenAPI YAML", "file": fpath, "line": line_no})
                    pending_param_name = ""
                m_resp = re.match(r"^\s*['\"]?(200|201|204|400|401|403|404|409)['\"]?\s*:", line)
                if m_resp:
                    st = int(m_resp.group(1))
                    calls.append({"method": cur_method, "raw_path": cur_path, "status": st, "error_code": None, "auth": "No/Invalid token" if st == 401 else ("Insufficient role" if st == 403 else ""), "fn": "OpenAPI YAML", "file": fpath, "line": line_no})

    if "content" in text and "page" in text and "totalElements" in text:
        pagination_clues.add("VIA_DTO_NESTED_PAGE")
    return {"calls": calls, "prefixes": prefixes, "base_urls": base_urls, "pagination_clues": pagination_clues}


def scan_postman_json(fpath: str, data: Any) -> dict[str, Any] | None:
    if not isinstance(data, dict) or "info" not in data or not isinstance(data.get("item"), list):
        return None
    calls: list[dict[str, Any]] = []
    dto_sets: list[dict[str, Any]] = []
    error_codes: dict[str, list[str]] = defaultdict(list)
    pagination_clues: set[str] = set()
    base_urls: set[str] = set()

    def walk_items(items: list[Any], folder: str = "") -> None:
        for item in items:
            if not isinstance(item, dict):
                continue
            name = item.get("name", "")
            if isinstance(item.get("item"), list):
                walk_items(item["item"], f"{folder}/{name}".strip("/"))
            req = item.get("request")
            if not isinstance(req, dict):
                continue
            method = str(req.get("method", "GET")).upper()
            url_obj = req.get("url", "")
            raw_url = url_obj.get("raw", "") if isinstance(url_obj, dict) else str(url_obj)
            if raw_url.startswith(("http://", "https://")):
                sp = urlsplit(raw_url)
                if not any(d in sp.netloc for d in IGNORE_HOST_DOMAINS):
                    base_urls.add(f"{sp.scheme}://{sp.netloc}")
            auth_hint = ""
            for h in req.get("header") or []:
                if isinstance(h, dict) and str(h.get("key", "")).lower() == "authorization":
                    val = str(h.get("value", ""))
                    m_jwt = JWT_RE.search(val)
                    if m_jwt:
                        pl = decode_b64url_json(m_jwt.group(1).split(".")[1]) or {}
                        role_val = pl.get("roles") or pl.get("role") or pl.get("authorities") or pl.get("scope") or pl.get("sub")
                        exp = pl.get("exp")
                        if isinstance(exp, (int, float)) and exp < time.time():
                            auth_hint = f"EXPIRED JWT ({role_val})"
                        elif role_val:
                            auth_hint = f"JWT {role_val}"
                        else:
                            auth_hint = "Bearer JWT"
                    elif val:
                        auth_hint = f"Bearer ({val[:24]})"

            statuses: list[int | None] = []
            for ev in item.get("event") or []:
                if isinstance(ev, dict) and ev.get("listen") == "test":
                    script = "\n".join((ev.get("script") or {}).get("exec") or [])
                    for sm in re.finditer(r"status\s*\(\s*(\d{3})\s*\)|code\s*\.\s*to\s*\.\s*(?:eql|equal)\(\s*(\d{3})\s*\)|responseCode\.code\s*===?\s*(\d{3})", script):
                        statuses.append(int(sm.group(1) or sm.group(2) or sm.group(3)))
                    if re.search(r"\bpage\s*\.\s*totalElements\b|\['page'\]\['totalElements'\]", script):
                        pagination_clues.add("VIA_DTO_NESTED_PAGE")
                    for cm in UPPER_SNAKE_RE.finditer(script):
                        _add_error_code(error_codes, cm.group(1), script[:80])

            # Check recorded Postman example responses
            for resp in item.get("response") or []:
                if isinstance(resp, dict):
                    if isinstance(resp.get("code"), int):
                        statuses.append(resp["code"])
                    rb = resp.get("body")
                    if isinstance(rb, str) and rb.strip().startswith("{"):
                        try:
                            robj = json.loads(rb)
                            if isinstance(robj, dict) and len(robj) >= 2:
                                label = "ErrorResponse" if ("status" in robj and ("code" in robj or "error" in robj)) else f"Response ({name})"
                                dto_sets.append({"name": label, "fields": list(robj.keys()), "file": fpath, "line": 0})
                                if "content" in robj and isinstance(robj.get("page"), dict):
                                    pagination_clues.add("VIA_DTO_NESTED_PAGE")
                                if isinstance(robj.get("code"), str):
                                    _add_error_code(error_codes, robj["code"], rb[:80])
                        except Exception:
                            pass

            body = req.get("body")
            if isinstance(body, dict) and isinstance(body.get("raw"), str):
                try:
                    parsed_body = json.loads(body["raw"])
                    if isinstance(parsed_body, dict) and len(parsed_body) >= 2:
                        dto_sets.append({"name": f"RequestBody ({name})", "fields": list(parsed_body.keys()), "file": fpath, "line": 0})
                except Exception:
                    pass

            if raw_url:
                for st in (statuses or [None]):
                    calls.append(
                        {
                            "method": method,
                            "raw_path": raw_url,
                            "status": st,
                            "error_code": None,
                            "auth": auth_hint or ("No token" if st == 401 else ""),
                            "fn": name,
                            "file": fpath,
                            "line": 0,
                        }
                    )

    walk_items(data["item"])
    return {
        "calls": calls,
        "dto_sets": dto_sets,
        "error_codes": error_codes,
        "pagination_clues": pagination_clues,
        "base_urls": base_urls,
    }


# ---------------------------------------------------------------------------
# JS/TS & Markdown / HTTP / Bruno / Shell Scanners
# ---------------------------------------------------------------------------

def scan_js_ts(fpath: str, text: str) -> dict[str, Any]:
    calls: list[dict[str, Any]] = []
    error_codes: dict[str, list[str]] = defaultdict(list)
    pagination_clues: set[str] = set()
    lines = text.splitlines()

    for idx, line in enumerate(lines):
        window = " ".join(lines[idx : min(len(lines), idx + 5)])
        method = None
        raw_path = None
        m = re.search(r"\b(?:axios|request|client|api|app|http)\.(get|post|put|patch|delete)\(\s*[`'\"]([^`'\"]+)[`'\"]", line, re.IGNORECASE)
        if m:
            method, raw_path = m.group(1).upper(), m.group(2)
        else:
            mf = re.search(r"\bfetch\(\s*[`'\"]([^`'\"]+)[`'\"]", line)
            if mf:
                raw_path = mf.group(1)
                mm = re.search(r"method\s*:\s*['\"](GET|POST|PUT|PATCH|DELETE)['\"]", window, re.IGNORECASE)
                method = mm.group(1).upper() if mm else "GET"
        if method and raw_path:
            st = None
            ms = re.search(r"(?:expect\(|toBe\(|===?\s*)(200|201|204|400|401|403|404|409)\b", window)
            if ms:
                st = int(ms.group(1))
            auth = ""
            if "authorization" in window.lower() or "bearer" in window.lower():
                if "admin" in window.lower():
                    auth = "ADMIN token"
                elif "user" in window.lower():
                    auth = "USER token"
                elif "expir" in window.lower():
                    auth = "EXPIRED token"
                else:
                    auth = "Bearer token"
            calls.append({"method": method, "raw_path": raw_path, "status": st, "error_code": None, "auth": auth, "fn": f"JS line {idx+1}", "file": fpath, "line": idx + 1})

    if ".page.totalElements" in text or "['page']['totalElements']" in text:
        pagination_clues.add("VIA_DTO_NESTED_PAGE")
    for line in lines:
        for cm in UPPER_SNAKE_RE.finditer(line):
            _add_error_code(error_codes, cm.group(1), line)
    return {"calls": calls, "error_codes": error_codes, "pagination_clues": pagination_clues}


GENERIC_REQ_RE = re.compile(
    r"(?:^|[\s|`(\"'])(GET|POST|PUT|PATCH|DELETE)\s+(?:`|['\"])?((?:https?://[^\s|`'\")]+)|(?:/[A-Za-z0-9_./{}:?=&,%+-]+))(?:`|['\"])?",
)
CURL_METHOD_URL_RE = re.compile(
    r"curl(?:\.exe)?[^\n]*?(?:-X\s+(GET|POST|PUT|PATCH|DELETE))?[^\n]*?['\"]?(https?://[^\s'\"`]+)['\"]?"
)
FENCED_JSON_RE = re.compile(r"```json[^\n]*\n([\s\S]*?)\n```", re.IGNORECASE)


def scan_text_and_markdown(fpath: str, text: str) -> dict[str, Any]:
    calls: list[dict[str, Any]] = []
    dto_sets: list[dict[str, Any]] = []
    error_codes: dict[str, list[str]] = defaultdict(list)
    prefixes: set[str] = set()
    base_urls: set[str] = set()
    pagination_clues: set[str] = set()
    lines = text.splitlines()

    # Bruno .bru method blocks
    if fpath.endswith(".bru"):
        bm = re.search(r"^(get|post|put|patch|delete)\s*\{[^}]*?url\s*:\s*(\S+)", text, re.MULTILINE | re.IGNORECASE)
        if bm:
            auth = "Bearer token" if "authorization" in text.lower() or "bearer" in text.lower() else ""
            calls.append({"method": bm.group(1).upper(), "raw_path": bm.group(2), "status": None, "error_code": None, "auth": auth, "fn": ".bru", "file": fpath, "line": 1})

    # Parse fenced JSON blocks in Markdown / text
    for m in FENCED_JSON_RE.finditer(text):
        block = m.group(1).strip()
        line_no = text[: m.start()].count("\n") + 1
        # Preceding line for context label
        ctx_line = lines[line_no - 2].strip() if line_no >= 2 else ""
        try:
            obj = json.loads(block)
        except Exception:
            obj = None
        if isinstance(obj, dict) and len(obj) >= 2:
            keys = [k for k in obj.keys() if IDENT_KEY_RE.match(str(k))]
            if keys:
                if "status" in obj and ("code" in obj or "error" in obj or "message" in obj):
                    lbl = "ErrorResponse"
                elif "content" in obj and ("page" in obj or "totalElements" in obj):
                    lbl = "PaginationResponse"
                    if isinstance(obj.get("page"), dict):
                        pagination_clues.add("VIA_DTO_NESTED_PAGE")
                else:
                    lbl = re.sub(r"^[#>*\s]+", "", ctx_line)[:40] or f"JSON example (line {line_no})"
                dto_sets.append({"name": lbl, "fields": keys, "file": fpath, "line": line_no})
                # Check 1 nested object DTO like brand: {"id":1,"name":"Apple"}
                for k, v in obj.items():
                    if isinstance(v, dict) and len(v) >= 2:
                        sub_keys = [sk for sk in v.keys() if IDENT_KEY_RE.match(str(sk))]
                        if sub_keys:
                            dto_sets.append({"name": f"Nested '{k}'", "fields": sub_keys, "file": fpath, "line": line_no})
            if isinstance(obj.get("code"), str):
                _add_error_code(error_codes, obj["code"], f"JSON example line {line_no}")

    # Detect URLs / Base URLs + Prefix + Requests + Error codes line by line
    seen_req: set[tuple[str, str, int]] = set()
    for line_no, line in enumerate(lines, start=1):
        # Detect base URLs with prefix e.g. http://localhost:8080/api/v1
        for um in re.finditer(r"https?://[A-Za-z0-9._-]+(?::\d+)?(/[A-Za-z0-9_./-]*)?", line):
            full_u = um.group(0)
            sp = urlsplit(full_u)
            if any(dom in sp.netloc.lower() for dom in IGNORE_HOST_DOMAINS):
                continue
            base_urls.add(f"{sp.scheme}://{sp.netloc}")
            p = sp.path.rstrip("/")
            if p and p != "/" and re.fullmatch(r"/(?:api(?:/v\d+)?|v\d+)", p):
                prefixes.add(p)

        # Generic HTTP method + path / curl
        for m in GENERIC_REQ_RE.finditer(line):
            method, target = m.group(1), m.group(2)
            if target.startswith("//"):
                continue
            sp = urlsplit(target) if target.startswith("http") else None
            if sp and any(dom in sp.netloc.lower() for dom in IGNORE_HOST_DOMAINS):
                continue
            key = (method, target, line_no)
            if key not in seen_req:
                seen_req.add(key)
                auth = "Authorization/Bearer" if ("bearer" in line.lower() or "authorization" in line.lower()) else ""
                st_m = re.search(r"(?:\||\s|->|→)\s*(200|201|204|400|401|403|404|409)\b", line)
                calls.append({"method": method, "raw_path": target, "status": int(st_m.group(1)) if st_m else None, "error_code": None, "auth": auth, "fn": f"line {line_no}", "file": fpath, "line": line_no})

        if "curl" in line.lower():
            for m in CURL_METHOD_URL_RE.finditer(line):
                method = (m.group(1) or ("POST" if " -d " in line else "GET")).upper()
                target = m.group(2)
                key = (method, target, line_no)
                if key not in seen_req:
                    seen_req.add(key)
                    auth = "Bearer token" if "bearer" in line.lower() else ""
                    calls.append({"method": method, "raw_path": target, "status": None, "error_code": None, "auth": auth, "fn": f"curl line {line_no}", "file": fpath, "line": line_no})

        # UPPER_SNAKE_CASE error codes on lines with tables / error / status hints
        for cm in UPPER_SNAKE_RE.finditer(line):
            _add_error_code(error_codes, cm.group(1), line)
        for sw in SINGLE_ERROR_WORDS:
            if re.search(rf"\b{sw}\b", line) and any(k in line.lower() for k in ("401", "403", "404", "400", "409", "code", "error")):
                _add_error_code(error_codes, sw, line)

    return {
        "calls": calls,
        "dto_sets": dto_sets,
        "error_codes": error_codes,
        "prefixes": prefixes,
        "base_urls": base_urls,
        "pagination_clues": pagination_clues,
    }


# ---------------------------------------------------------------------------
# Python AST Extractor (handles existing Python instructor scripts too)
# ---------------------------------------------------------------------------

class PyContractVisitor(ast.NodeVisitor):
    def __init__(self, fpath: str, text: str, token_vars: dict[str, str]) -> None:
        self.fpath = fpath
        self.text = text
        self.lines = text.splitlines()
        self.token_vars = token_vars
        self.global_strs: dict[str, str] = {}
        self.prefixes: set[str] = set()
        self.base_urls: set[str] = set()
        self.calls: list[dict[str, Any]] = []
        self.dto_sets: list[dict[str, Any]] = []
        self.error_codes: dict[str, list[str]] = defaultdict(list)
        self.validations: list[dict[str, Any]] = []
        self.pagination_clues: set[str] = set()

        self._handled_call_ids: set[int] = set()
        self._current_fn: str = "<module>"
        self._current_decorators: list[dict[str, Any]] = []
        self._local_strs: dict[str, str] = {}
        self._local_iter_lists: dict[str, list[str]] = {}
        self._fn_post_statuses: dict[int, int] = {}

    def run(self) -> None:
        try:
            tree = ast.parse(self.text)
        except SyntaxError:
            return
        self._collect_globals(tree)
        self.visit(tree)
        self._scan_string_error_codes(tree)

    def _collect_globals(self, tree: ast.Module) -> None:
        for stmt in tree.body:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                name = stmt.targets[0].id
                val_str = self._eval_str(stmt.value)
                if val_str is not None:
                    self.global_strs[name] = val_str
                    upper = name.upper()
                    if "PREFIX" in upper:
                        self.prefixes.add(val_str)
                    elif upper in ("BASE", "BASE_URL", "URL", "HOST"):
                        self.base_urls.add(val_str)
                self._check_named_keyset(name, stmt.value, stmt.lineno)

        for node in ast.walk(tree):
            if isinstance(node, ast.Assign):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Attribute) and tgt.attr.lower() == "prefix":
                        s = self._eval_str(node.value)
                        if s:
                            s = re.sub(r"\{args\.([A-Za-z0-9_]+)\}", r"{\1}", s)
                            self.prefixes.add(s)

    def _check_named_keyset(self, name: str, value: ast.AST, lineno: int) -> None:
        upper = name.upper()
        if any(tag in upper for tag in ("KEY", "KEYS", "FIELD", "FIELDS", "DTO", "ATTR", "COLUMNS")):
            keys = self._extract_ident_strings(value)
            if len(keys) >= 2:
                self.dto_sets.append({"name": name, "fields": keys, "file": self.fpath, "line": lineno})
        elif upper.startswith("EXPECTED_") and isinstance(value, ast.List) and value.elts:
            first = value.elts[0]
            if isinstance(first, ast.Dict):
                keys = [k.value for k in first.keys if isinstance(k, ast.Constant) and isinstance(k.value, str) and IDENT_KEY_RE.match(k.value)]
                if len(keys) >= 2:
                    self.dto_sets.append({"name": name, "fields": keys, "file": self.fpath, "line": lineno})

    def _extract_ident_strings(self, node: ast.AST) -> list[str]:
        if isinstance(node, (ast.List, ast.Set, ast.Tuple)):
            out = []
            for elt in node.elts:
                if isinstance(elt, ast.Constant) and isinstance(elt.value, str) and IDENT_KEY_RE.match(elt.value):
                    if elt.value.upper() not in HTTP_METHODS:
                        out.append(elt.value)
                else:
                    return []
            return out
        return []

    def _eval_str(self, node: ast.AST) -> str | None:
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            return node.value
        if isinstance(node, ast.Name):
            return self._local_strs.get(node.id, self.global_strs.get(node.id))
        if isinstance(node, ast.JoinedStr):
            parts = []
            for v in node.values:
                if isinstance(v, ast.Constant) and isinstance(v.value, str):
                    parts.append(v.value)
                elif isinstance(v, ast.FormattedValue):
                    parts.append(self._format_placeholder(v.value))
            return "".join(parts)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            left = self._eval_str(node.left)
            right = self._eval_str(node.right)
            if left is not None and right is not None:
                return left + right
            if left is not None:
                return left + self._format_placeholder(node.right)
            if right is not None:
                return self._format_placeholder(node.left) + right
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Attribute) and node.func.attr == "get":
                if len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
                    return node.args[1].value
            if isinstance(node.func, ast.Attribute) and node.func.attr == "rstrip" and isinstance(node.func.value, ast.AST):
                return self._eval_str(node.func.value)
        return None

    def _format_placeholder(self, node: ast.AST) -> str:
        if isinstance(node, ast.Name):
            return "{" + node.id + "}"
        if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant) and isinstance(node.slice.value, str):
            return "{" + node.slice.value + "}"
        if isinstance(node, ast.Attribute):
            return "{" + node.attr + "}"
        return "{val}"

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        old = (self._current_fn, self._local_strs, self._local_iter_lists, self._current_decorators, self._fn_post_statuses)
        self._current_fn = node.name
        self._local_strs = {}
        self._local_iter_lists = {}
        self._current_decorators = self._parse_decorators(node.decorator_list)

        for dec in self._current_decorators:
            params, rows = dec["params"], dec["rows"]
            if len(params) == 1:
                p = params[0]
                if all(isinstance(r, str) for r in rows):
                    self._local_iter_lists[p] = list(rows)
                    if p in ("field", "fields") or "required" in node.name.lower():
                        self.validations.append({"kind": "required_fields", "name": node.name, "items": list(rows)})
                elif rows:
                    self.validations.append({"kind": "cases", "name": node.name, "params": params, "items": rows[:15]})
            elif len(params) >= 2 and rows:
                self.validations.append({"kind": "cases", "name": node.name, "params": params, "items": rows[:15]})
                for row in rows:
                    if isinstance(row, (list, tuple)) and len(row) == len(params):
                        for p, v in zip(params, row):
                            if isinstance(v, str) and (v.startswith("/") or "?" in v):
                                self._local_iter_lists.setdefault(p, []).append(v)

        self._fn_post_statuses = self._scan_fn_body_hints(node)
        for stmt in node.body:
            if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and isinstance(stmt.targets[0], ast.Name):
                s = self._eval_str(stmt.value)
                if s is not None:
                    self._local_strs[stmt.targets[0].id] = s

        self.generic_visit(node)
        self._current_fn, self._local_strs, self._local_iter_lists, self._current_decorators, self._fn_post_statuses = old

    visit_AsyncFunctionDef = visit_FunctionDef

    def _scan_fn_body_hints(self, fn_node: ast.FunctionDef) -> dict[int, int]:
        hints: dict[int, int] = {}
        for idx, stmt in enumerate(fn_node.body):
            if isinstance(stmt, ast.Assert) and isinstance(stmt.test, ast.Compare) and len(stmt.test.comparators) == 1:
                left_txt = ast.unparse(stmt.test.left) if hasattr(ast, "unparse") else ""
                if any(k in left_txt.lower() for k in ("status", "code")):
                    c = stmt.test.comparators[0]
                    if isinstance(c, ast.Constant) and isinstance(c.value, int) and 100 <= c.value <= 599 and idx > 0:
                        hints[fn_node.body[idx - 1].lineno] = c.value
        return hints

    def _parse_decorators(self, decs: list[ast.AST]) -> list[dict[str, Any]]:
        out = []
        for dec in decs:
            if not isinstance(dec, ast.Call):
                continue
            fname = self._call_name(dec.func).lower()
            if not (fname.endswith("cases") or fname.endswith("parametrize")):
                continue
            if len(dec.args) >= 2 and isinstance(dec.args[0], ast.Constant) and isinstance(dec.args[0].value, str):
                params = [p.strip() for p in dec.args[0].value.split(",") if p.strip()]
                rows = _safe_eval_simple(dec.args[1])
                if isinstance(rows, list):
                    out.append({"params": params, "rows": rows})
        return out

    def visit_Assign(self, node: ast.Assign) -> None:
        if self._current_fn != "<module>" and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            s = self._eval_str(node.value)
            if s is not None:
                self._local_strs[node.targets[0].id] = s
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        if any(isinstance(op, (ast.In, ast.NotIn)) for op in node.ops):
            self.generic_visit(node)
            return
        candidates = [node.left] + list(node.comparators)
        for idx, c in enumerate(candidates):
            keys = self._extract_dto_keys_from_expr(c)
            if len(keys) >= 2 and not all(k.startswith("test_") for k in keys):
                other = candidates[1 - idx] if len(candidates) == 2 else None
                label = ast.unparse(other) if (other is not None and hasattr(ast, "unparse")) else self._current_fn
                self.dto_sets.append({"name": label[:50], "fields": keys, "file": self.fpath, "line": node.lineno})
        self.generic_visit(node)

    def _extract_dto_keys_from_expr(self, node: ast.AST) -> list[str]:
        if isinstance(node, (ast.Set, ast.List, ast.Tuple)):
            return self._extract_ident_strings(node)
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in ("sorted", "set"):
            if node.args:
                return self._extract_ident_strings(node.args[0])
        return []

    def visit_Subscript(self, node: ast.Subscript) -> None:
        if hasattr(ast, "unparse"):
            txt = ast.unparse(node)
            if "['page']" in txt and any(k in txt for k in ("totalElements", "totalPages", "size", "number")):
                self.pagination_clues.add("VIA_DTO_NESTED_PAGE")
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        call_name = self._call_name(node.func).lower()
        if call_name in ("expect", "e") and len(node.args) >= 2:
            if isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str):
                lbl = node.args[0].value
                keys = self._extract_dto_keys_from_expr(node.args[1])
                if len(keys) >= 2 and any(w in lbl.lower() for w in ("dto", "field", "key", "page")):
                    self.dto_sets.append({"name": lbl, "fields": keys, "file": self.fpath, "line": node.lineno})

        if id(node) not in self._handled_call_ids:
            self._inspect_http_call(node, call_name)
        self.generic_visit(node)

    def _call_name(self, func: ast.AST) -> str:
        if isinstance(func, ast.Name):
            return func.id
        if isinstance(func, ast.Attribute):
            return func.attr
        return ""

    def _inspect_http_call(self, node: ast.Call, call_name: str) -> None:
        if call_name in ("ok", "error", "expect_status", "assert_status") and node.args:
            inner = node.args[0]
            if isinstance(inner, ast.Call):
                exp_status = node.args[1].value if (len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, int)) else None
                err_code = node.args[2].value if (call_name == "error" and len(node.args) >= 3 and isinstance(node.args[2], ast.Constant) and isinstance(node.args[2].value, str)) else None
                extracted = self._extract_core_http(inner)
                if extracted:
                    self._handled_call_ids.add(id(inner))
                    self._emit_call(extracted, exp_status, err_code, node)
                    return

        extracted = self._extract_core_http(node)
        if extracted:
            exp_status = extracted.pop("inline_status", None)
            if exp_status is None:
                exp_status = self._fn_post_statuses.get(node.lineno)
            self._emit_call(extracted, exp_status, None, node)

    def _extract_core_http(self, node: ast.Call) -> dict[str, Any] | None:
        fname = self._call_name(node.func).lower()
        method_values: list[str] = []
        path_node: ast.AST | None = None
        inline_status: int | None = None

        if fname in {"get", "post", "put", "patch", "delete"}:
            if isinstance(node.func, ast.Attribute) and node.func.attr == "get":
                arg0_str = self._eval_str(node.args[0]) if node.args else None
                if not arg0_str or not (arg0_str.startswith("/") or arg0_str.startswith("http") or "?" in arg0_str):
                    return None
            method_values = [fname.upper()]
            path_node = node.args[0] if node.args else next((kw.value for kw in node.keywords if kw.arg in ("url", "path")), None)
        else:
            for idx, arg in enumerate(node.args[:3]):
                s = self._eval_str(arg)
                if s and s.upper() in HTTP_METHODS:
                    method_values = [s.upper()]
                    if idx + 1 < len(node.args):
                        path_node = node.args[idx + 1]
                    if idx + 2 < len(node.args) and isinstance(node.args[idx + 2], ast.Constant):
                        v = node.args[idx + 2].value
                        if isinstance(v, int) and 100 <= v <= 599:
                            inline_status = v
                    break
                elif isinstance(arg, ast.Name) and arg.id in self._local_iter_lists:
                    vals = [x.upper() for x in self._local_iter_lists[arg.id] if x.upper() in HTTP_METHODS]
                    if vals:
                        method_values = vals
                        if idx + 1 < len(node.args):
                            path_node = node.args[idx + 1]
                        if idx + 2 < len(node.args) and isinstance(node.args[idx + 2], ast.Constant):
                            v = node.args[idx + 2].value
                            if isinstance(v, int) and 100 <= v <= 599:
                                inline_status = v
                        break
            if not method_values:
                for kw in node.keywords:
                    if kw.arg == "method":
                        ms = self._eval_str(kw.value)
                        if ms and ms.upper() in HTTP_METHODS:
                            method_values = [ms.upper()]
                    elif kw.arg in ("url", "path"):
                        path_node = kw.value

        if not method_values and fname == "clean" and node.args:
            method_values = ["DELETE"]
            path_node = node.args[0]
        if not method_values or path_node is None:
            return None

        if inline_status is None:
            for kw in node.keywords:
                if kw.arg in ("status", "expected", "expected_status", "expect_status") and isinstance(kw.value, ast.Constant) and isinstance(kw.value.value, int):
                    inline_status = kw.value.value

        raw_paths: list[str] = []
        if isinstance(path_node, ast.Name) and path_node.id in self._local_iter_lists:
            raw_paths.extend(self._local_iter_lists[path_node.id])
        else:
            resolved = self._eval_str(path_node)
            if resolved:
                expanded = False
                for var_name, samples in self._local_iter_lists.items():
                    token = "{" + var_name + "}"
                    if token in resolved and all(isinstance(x, (str, int, float)) for x in samples):
                        for s_val in samples:
                            raw_paths.append(resolved.replace(token, str(s_val)))
                        expanded = True
                        break
                if not expanded:
                    raw_paths.append(resolved)

        valid_paths = [p for p in raw_paths if p.startswith("/") or p.startswith("http") or "?" in p]
        if not valid_paths:
            return None

        return {
            "methods": method_values,
            "paths": valid_paths,
            "auth": self._detect_auth_hint(node),
            "inline_status": inline_status,
            "line": node.lineno,
        }

    def _detect_auth_hint(self, node: ast.Call) -> str:
        snippet = ast.unparse(node) if hasattr(ast, "unparse") else self.lines[node.lineno - 1]
        lower = (snippet + " " + self._current_fn).lower()
        for tname in self.token_vars:
            if tname.lower() in lower:
                return tname
        if "no_token" in lower or "unauth" in lower or "anonymous" in lower:
            return "No token"
        if "expired" in lower:
            return "EXPIRED token"
        if "admin" in lower:
            return "ADMIN token"
        if "user" in lower or "forbidden" in lower:
            return "USER / non-admin"
        for kw in node.keywords:
            if kw.arg in ("headers", "token", "auth"):
                val_txt = ast.unparse(kw.value) if hasattr(ast, "unparse") else ""
                if "bearer" in val_txt.lower() or "authorization" in val_txt.lower():
                    return val_txt[:40]
        return ""

    def _emit_call(self, extracted: dict[str, Any], exp_status: int | None, err_code: str | None, node: ast.Call) -> None:
        if err_code:
            _add_error_code(self.error_codes, err_code, f"HTTP {exp_status or '?'} in {self._current_fn}()")
        for m in extracted["methods"]:
            for raw_p in extracted["paths"]:
                self.calls.append(
                    {
                        "method": m,
                        "raw_path": raw_p,
                        "status": exp_status,
                        "error_code": err_code,
                        "auth": extracted["auth"],
                        "fn": self._current_fn,
                        "file": self.fpath,
                        "line": extracted["line"],
                    }
                )

    def _scan_string_error_codes(self, tree: ast.Module) -> None:
        parent_map: dict[int, ast.AST] = {}
        for parent in ast.walk(tree):
            for child in ast.iter_child_nodes(parent):
                parent_map[id(child)] = parent
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Constant) and isinstance(node.value, str)):
                continue
            val = node.value
            parent = parent_map.get(id(node))
            if isinstance(parent, ast.Call) and self._call_name(parent.func) in ("get", "getenv"):
                if hasattr(ast, "unparse") and "environ" in ast.unparse(parent):
                    continue
            line_ctx = self.lines[node.lineno - 1].strip() if node.lineno <= len(self.lines) else ""
            if re.fullmatch(r"[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+", val):
                _add_error_code(self.error_codes, val, line_ctx)
            elif val in SINGLE_ERROR_WORDS and any(k in line_ctx.lower() for k in ("error", "code", "401", "403", "404", "400", "409")):
                _add_error_code(self.error_codes, val, line_ctx)


# ---------------------------------------------------------------------------
# Analysis Orchestrator
# ---------------------------------------------------------------------------

def detect_pagination_mode(
    dto_sets: list[dict[str, Any]], query_params: dict[str, list[str]], file_texts: dict[str, str], clues: set[str]
) -> str | None:
    has_nested = any("content" in d["fields"] and "page" in d["fields"] for d in dto_sets) or "VIA_DTO_NESTED_PAGE" in clues
    has_flat = any("content" in d["fields"] and any(k in d["fields"] for k in ("totalElements", "totalPages")) for d in dto_sets)
    has_page_params = any(k.lower() in PAGINATION_PARAMS for k in query_params)
    if has_nested:
        return "VIA_DTO"
    if has_flat:
        return "FLAT_PAGE"
    if has_page_params or any("content" in d["fields"] for d in dto_sets):
        joined = "\n".join(file_texts.values())
        if re.search(r"['\"]page['\"][^\n]{0,60}['\"]totalElements['\"]|\.page\.totalElements", joined):
            return "VIA_DTO"
        return "PAGED_UNKNOWN"
    return None


def collect_exam_model(inputs: list[str], forced_package: str | None = None) -> dict[str, Any]:
    files = collect_files(inputs)
    if not files:
        return {"files": {}, "empty": True}

    file_texts: dict[str, str] = {rel_display(fp): read_text(fp) for fp in files}
    jwts, dynamic_dicts = scan_jwts(file_texts)
    token_var_map = {vn: j["token"] for j in jwts for vn in j["var_names"]}
    keys = scan_keys(file_texts)

    all_prefixes: set[str] = set()
    all_base_urls: set[str] = set()
    all_calls: list[dict[str, Any]] = []
    all_dto_sets: list[dict[str, Any]] = []
    all_error_codes: dict[str, list[str]] = defaultdict(list)
    all_validations: list[dict[str, Any]] = []
    pagination_clues: set[str] = set()
    entities: list[dict[str, Any]] = []
    boot_packages: list[str] = []

    for fpath, text in file_texts.items():
        if fpath.endswith(".py"):
            vis = PyContractVisitor(fpath, text, token_var_map)
            vis.run()
            all_prefixes.update(vis.prefixes)
            all_base_urls.update(vis.base_urls)
            all_calls.extend(vis.calls)
            all_dto_sets.extend(vis.dto_sets)
            for k, v in vis.error_codes.items():
                all_error_codes[k].extend(v)
            all_validations.extend(vis.validations)
            pagination_clues.update(vis.pagination_clues)
        elif fpath.endswith(".java"):
            jr = scan_java_file(fpath, text)
            if jr["boot_package"]:
                boot_packages.append(jr["boot_package"])
            if jr["entity"]:
                entities.append(jr["entity"])
            all_calls.extend(jr["calls"])
            all_dto_sets.extend(jr["dto_sets"])
            for k, v in jr["error_codes"].items():
                all_error_codes[k].extend(v)
            pagination_clues.update(jr["pagination_clues"])
        elif fpath.endswith(".json"):
            try:
                parsed = json.loads(text)
            except Exception:
                parsed = None
            if parsed is not None:
                oa = scan_openapi_json(fpath, parsed)
                if oa:
                    all_calls.extend(oa["calls"])
                    all_dto_sets.extend(oa["dto_sets"])
                    all_prefixes.update(oa["prefixes"])
                    all_base_urls.update(oa["base_urls"])
                    pagination_clues.update(oa["pagination_clues"])
                else:
                    pm = scan_postman_json(fpath, parsed)
                    if pm:
                        all_calls.extend(pm["calls"])
                        all_dto_sets.extend(pm["dto_sets"])
                        all_base_urls.update(pm["base_urls"])
                        for k, v in pm["error_codes"].items():
                            all_error_codes[k].extend(v)
                        pagination_clues.update(pm["pagination_clues"])
        elif fpath.endswith((".yaml", ".yml")):
            oy = scan_openapi_yaml(fpath, text)
            if oy:
                all_calls.extend(oy["calls"])
                all_prefixes.update(oy["prefixes"])
                all_base_urls.update(oy["base_urls"])
                pagination_clues.update(oy["pagination_clues"])
            else:
                res = scan_text_and_markdown(fpath, text)
                all_calls.extend(res["calls"])
                for k, v in res["error_codes"].items():
                    all_error_codes[k].extend(v)
        elif fpath.endswith((".js", ".ts", ".mjs", ".cjs")):
            js = scan_js_ts(fpath, text)
            all_calls.extend(js["calls"])
            for k, v in js["error_codes"].items():
                all_error_codes[k].extend(v)
            pagination_clues.update(js["pagination_clues"])
        else:
            res = scan_text_and_markdown(fpath, text)
            all_calls.extend(res["calls"])
            all_dto_sets.extend(res["dto_sets"])
            all_prefixes.update(res["prefixes"])
            all_base_urls.update(res["base_urls"])
            for k, v in res["error_codes"].items():
                all_error_codes[k].extend(v)
            pagination_clues.update(res["pagination_clues"])

    # Determine strip prefixes carefully
    literal_prefixes = [p for p in all_prefixes if p.startswith("/") and "{" not in p]
    endpoint_statuses: dict[tuple[str, str], set[str]] = defaultdict(set)
    endpoint_auths: dict[tuple[str, str], set[str]] = defaultdict(set)
    query_params: dict[str, list[str]] = defaultdict(list)
    query_params_by_path: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    security_rows: list[tuple[str, str, str, str]] = []
    seen_sec: set[tuple[str, str, str, str]] = set()

    for c in all_calls:
        norm_path, params = normalize_url_and_params(c["raw_path"], literal_prefixes)
        key = (c["method"], norm_path)
        st = str(c["status"]) if c["status"] is not None else "?"
        endpoint_statuses[key].add(st)
        if c["auth"]:
            endpoint_auths[key].add(c["auth"])
        for pk, pv in params:
            if pv not in query_params[pk] and len(query_params[pk]) < 10:
                query_params[pk].append(pv)
            if pv not in query_params_by_path[norm_path][pk] and len(query_params_by_path[norm_path][pk]) < 10:
                query_params_by_path[norm_path][pk].append(pv)
        if c["auth"] or c["status"] in (401, 403):
            auth_lbl = c["auth"] or ("No/Invalid token" if c["status"] == 401 else "Insufficient role")
            sec_tuple = (c["method"], norm_path, auth_lbl, st)
            if sec_tuple not in seen_sec:
                seen_sec.add(sec_tuple)
                security_rows.append(sec_tuple)

    # Deduplicate DTO sets
    dedup_dtos: list[dict[str, Any]] = []
    seen_field_sigs: set[tuple[str, ...]] = set()

    def dto_priority(d: dict[str, Any]) -> tuple[int, str]:
        nm = d["name"]
        if "error" in nm.lower() or ("status" in d["fields"] and ("code" in d["fields"] or "error" in d["fields"])):
            return (0, nm)
        if nm.startswith("EXPECTED_"):
            return (3, nm)
        if any(w in nm.lower() for w in ("dto", "keys", "fields", "response", "request")):
            return (1, nm)
        return (2, nm)

    for d in sorted(all_dto_sets, key=dto_priority):
        sig = tuple(sorted(set(d["fields"])))
        if sig not in seen_field_sigs:
            seen_field_sigs.add(sig)
            dedup_dtos.append(d)

    pagination_mode = detect_pagination_mode(dedup_dtos, query_params, file_texts, pagination_clues)
    payload_samples = [j["payload"] for j in jwts] + [d["payload"] for d in dynamic_dicts]
    converter_analysis = infer_converter_analysis(payload_samples)

    # Base package resolution
    if forced_package:
        base_package = forced_package
    elif boot_packages:
        base_package = boot_packages[0]
    elif entities and entities[0]["package"]:
        epkg = entities[0]["package"]
        base_package = re.sub(r"\.(entities|entity|models|domain)$", "", epkg)
    else:
        base_package = "sit.int261.exam"

    return {
        "empty": False,
        "files": file_texts,
        "base_urls": sorted(all_base_urls),
        "prefixes": sorted(all_prefixes),
        "literal_prefixes": literal_prefixes,
        "keys": keys,
        "jwts": jwts,
        "dynamic_dicts": dynamic_dicts,
        "converter_analysis": converter_analysis,
        "entities": entities,
        "base_package": base_package,
        "endpoint_statuses": endpoint_statuses,
        "endpoint_auths": endpoint_auths,
        "query_params": query_params,
        "query_params_by_path": query_params_by_path,
        "security_rows": security_rows,
        "dtos": dedup_dtos,
        "pagination_mode": pagination_mode,
        "error_codes": all_error_codes,
        "validations": all_validations,
    }


def render_report(model: dict[str, Any]) -> str:
    if model.get("empty"):
        return "No readable files found in the specified path(s)."

    out: list[str] = []
    out.append("=" * 72)
    out.append("INT261 EXAM CONTRACT & TEST INSPECTOR")
    out.append("=" * 72)
    out.append(f"Files scanned ({len(model['files'])}): " + ", ".join(model["files"].keys()))
    out.append(f"Target Java Base Package: {model['base_package']}")
    if model["base_urls"]:
        out.append("Detected Base URL(s): " + ", ".join(model["base_urls"]))
    if model["prefixes"]:
        out.append("Detected API Prefix:  " + ", ".join(model["prefixes"]))

    if model["entities"]:
        out.append("\n## JPA @Entity Classes Found")
        for e in model["entities"]:
            fnames = [f"{f['name']}:{f['type']}" + (f"[{f['relation']}]" if f["relation"] else "") for f in e["fields"]]
            out.append(f"- {e['package']}.{e['name']} ({len(e['fields'])} fields): {', '.join(fnames)}")

    if model["keys"]:
        out.append("\n## 1. Public Key / JWKS Config")
        for k in model["keys"]:
            out.append(f"- [{k['kind']}] {k['file']}:{k['line']} -> {k['preview']}")
            out.append(f"  Config -> {k['config']}")

    if model["jwts"] or model["dynamic_dicts"]:
        out.append("\n## 2. JWT Tokens & Claims Analysis")
        for idx, j in enumerate(model["jwts"], start=1):
            vars_str = f" (var: {', '.join(sorted(j['var_names']))})" if j["var_names"] else ""
            loc = f"{j['locations'][0][0]}:{j['locations'][0][1]}"
            exp_str = f" | {j['exp_info']}" if j["exp_info"] else ""
            out.append(f"- Token #{idx}{vars_str} [{loc}]{exp_str}")
            out.append(f"  Header : {json.dumps(j['header'], ensure_ascii=False)}")
            out.append(f"  Payload: {json.dumps(j['payload'], ensure_ascii=False)}")
        for d in model["dynamic_dicts"]:
            out.append(f"- Dynamic JWT Payload Dict [{d['file']}:{d['line']}]: {json.dumps(d['payload'], ensure_ascii=False)}")
        if model["converter_analysis"]["snippets"]:
            out.append("\n### Suggested SecurityConfig jwtAuthenticationConverter():")
            for snip in model["converter_analysis"]["snippets"]:
                out.append("```java\n" + snip + "\n```")

    if model["security_rows"] or model["jwts"] or model["dynamic_dicts"] or model["keys"]:
        out.append("\n## 3. Security Matrix (Auth & Roles)")
        if model["security_rows"]:
            for method, path, auth_lbl, status in model["security_rows"]:
                out.append(f"- {method:6} {path:<30} | {auth_lbl:<22} -> HTTP {status}")
        else:
            out.append("- JWT/Key detected, but no explicit 401/403 endpoint calls matched.")

    out.append("\n## 4. Endpoints & Expected HTTP Statuses")
    if model["endpoint_statuses"]:
        for (method, path) in sorted(model["endpoint_statuses"].keys(), key=lambda x: (x[1], x[0])):
            sts = ", ".join(sorted(model["endpoint_statuses"][(method, path)]))
            auths = sorted(model["endpoint_auths"].get((method, path), set()))
            auth_note = f" [auth: {', '.join(auths)}]" if auths else ""
            out.append(f"- {method:6} {path:<35} -> [{sts}]{auth_note}")
    else:
        out.append("- No endpoints extracted.")

    out.append("\n## 5. Query Parameters (Filtering / Pagination / Sort)")
    if model["query_params"]:
        for param in sorted(model["query_params"].keys()):
            samples = [repr(v) for v in model["query_params"][param][:6]]
            out.append(f"- {param:<20} samples: {', '.join(samples)}")
    else:
        out.append("- No query parameters detected.")

    out.append("\n## 6. DTO Field Contracts & Pagination Style")
    pm = model["pagination_mode"]
    if pm == "VIA_DTO":
        out.append("- Pagination Mode: VIA_DTO (nested 'page' object -> MUST add @EnableSpringDataWebSupport(pageSerializationMode = VIA_DTO))")
    elif pm == "FLAT_PAGE":
        out.append("- Pagination Mode: Flat Spring Page JSON (top-level content + totalElements/totalPages)")
    elif pm == "PAGED_UNKNOWN":
        out.append("- Pagination Mode: Paged params/content detected (check nested 'page' [VIA_DTO] vs flat Page)")

    if model["dtos"]:
        for d in model["dtos"]:
            out.append(f"- {d['name']} ({d['file']}:{d['line']}):")
            out.append(f"  fields ({len(d['fields'])}): {d['fields']}")
    elif not pm:
        out.append("- No explicit DTO key assertions detected.")

    out.append("\n## 7. Error Codes (GlobalExceptionHandler / SecurityConfig)")
    if model["error_codes"]:
        for code in sorted(model["error_codes"].keys()):
            out.append(f"- {code:<25} (e.g. {model['error_codes'][code][0]})")
    else:
        out.append("- No UPPER_SNAKE_CASE error codes detected.")

    if model["validations"]:
        out.append("\n## 8. Validation & Boundary Cases")
        for v in model["validations"]:
            if v["kind"] == "required_fields":
                out.append(f"- {v['name']} required fields: {v['items']}")
            else:
                preview = ", ".join(repr(x) for x in v["items"][:8])
                more = f" ... (+{len(v['items']) - 8})" if len(v["items"]) > 8 else ""
                out.append(f"- {v['name']} ({', '.join(v['params'])}): {preview}{more}")

    return "\n".join(out)


# ---------------------------------------------------------------------------
# Spring Boot 4.2 Java Code Generator (--gen-java)
# ---------------------------------------------------------------------------

def _sanitize_java_ident(raw: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "", raw)
    if not cleaned or not cleaned[0].isalpha():
        cleaned = "param" + cleaned
    return cleaned


def _cap(name: str) -> str:
    return name[0].upper() + name[1:] if name else name


def _detect_error_schema(model: dict[str, Any]) -> dict[str, bool]:
    """Detect whether exam uses code + fieldErrors or standard status/error/message/path."""
    has_code = bool(model["error_codes"])
    has_field_errors = False
    for d in model["dtos"]:
        fset = set(d["fields"])
        if "status" in fset and ("code" in fset or "fieldErrors" in fset or "error" in fset):
            if "code" in fset:
                has_code = True
            if "fieldErrors" in fset:
                has_field_errors = True
    return {"has_code": has_code, "has_field_errors": has_field_errors}


def _gen_security_config(model: dict[str, Any]) -> str:
    pkg = model["base_package"]
    err_schema = _detect_error_schema(model)
    prefix = model["literal_prefixes"][0].rstrip("/") if len(model["literal_prefixes"]) == 1 else ""

    # Build .requestMatchers rules from Security Matrix / Endpoints
    rules_by_key: dict[tuple[str, str], set[str]] = defaultdict(set)
    role_hints: dict[tuple[str, str], str] = {}
    for method, path, auth_lbl, st in model["security_rows"]:
        full_path = path if (not prefix or path.startswith(prefix)) else f"{prefix}{path}"
        wildcard_path = re.sub(r"\{[^}]+\}", "*", full_path)
        rules_by_key[(method, wildcard_path)].add(st)
        lower_auth = auth_lbl.lower()
        if "user" in lower_auth and st == "403":
            role_hints[(method, wildcard_path)] = "ADMIN"

    # Add public permitAll endpoints seen with 200 and no auth/401/403 anywhere on same key
    sec_keys = set(rules_by_key.keys())
    matcher_lines: list[str] = ['                        .requestMatchers("/h2-console/**", "/error").permitAll()']
    has_any_auth_signal = bool(model["security_rows"] or model["jwts"] or model["dynamic_dicts"] or model["keys"])

    for (method, wpath) in sorted(rules_by_key.keys(), key=lambda x: (x[1], x[0])):
        statuses = rules_by_key[(method, wpath)]
        if "403" in statuses:
            role = role_hints.get((method, wpath), "ADMIN")
            # Check if permission style ':' detected
            claims = model["converter_analysis"]["claims"]
            perm_sample = next((s for c in claims if c["has_colon"] for s in c["samples"] if ":" in s), None)
            if perm_sample:
                matcher_lines.append(f'                        .requestMatchers(HttpMethod.{method}, "{wpath}").hasAuthority("{perm_sample}") // TODO: verify required authority')
            else:
                matcher_lines.append(f'                        .requestMatchers(HttpMethod.{method}, "{wpath}").hasRole("{role}") // Detected 403 restriction — verify role')
        elif "401" in statuses or (method, wpath) in rules_by_key:
            matcher_lines.append(f'                        .requestMatchers(HttpMethod.{method}, "{wpath}").authenticated()')

    if not has_any_auth_signal and model["endpoint_statuses"]:
        matcher_lines.append("                        // Note: No JWT/401/403 detected in exam input; permitting discovered endpoints by default")
        matcher_lines.append('                        .anyRequest().permitAll()')
    else:
        for (method, path), sts in sorted(model["endpoint_statuses"].items(), key=lambda x: (x[0][1], x[0][0])):
            full_path = path if (not prefix or path.startswith(prefix)) else f"{prefix}{path}"
            wildcard_path = re.sub(r"\{[^}]+\}", "*", full_path)
            if (method, wildcard_path) not in sec_keys and not model["endpoint_auths"].get((method, path)):
                if any(s in sts for s in ("200", "201", "204")) and method == "GET":
                    matcher_lines.append(f'                        // .requestMatchers(HttpMethod.{method}, "{wildcard_path}").permitAll() // check spec if public')
        matcher_lines.append("                        .anyRequest().authenticated()")

    # Error JSON builder matching detected Error DTO
    if err_schema["has_code"] or err_schema["has_field_errors"]:
        fmt_401 = '"{\\"status\\":%d,\\"code\\":\\"%s\\",\\"message\\":\\"%s\\",\\"path\\":\\"%s\\",\\"fieldErrors\\":[]}"'
        code_401 = '"UNAUTHORIZED"'
        code_403 = '"FORBIDDEN"'
    else:
        fmt_401 = '"{\\"status\\":%d,\\"error\\":\\"%s\\",\\"message\\":\\"%s\\",\\"path\\":\\"%s\\"}"'
        code_401 = '"Unauthorized"'
        code_403 = '"Forbidden"'

    # JwtDecoder bean if RSA JWK JSON was found
    jwk_bean = ""
    jwk_imports = ""
    jwk_item = next((k for k in model["keys"] if k.get("jwk_json")), None)
    if jwk_item:
        jwk_escaped = jwk_item["jwk_json"].replace("\\", "\\\\").replace('"', '\\"')
        jwk_imports = (
            "import com.nimbusds.jose.jwk.RSAKey;\n"
            "import org.springframework.security.oauth2.jwt.JwtDecoder;\n"
            "import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;\n"
            "import java.security.interfaces.RSAPublicKey;\n"
        )
        jwk_bean = f"""
    // Auto-generated from JWK found in {jwk_item['file']}
    @Bean
    public JwtDecoder jwtDecoder() throws Exception {{
        String jwkJson = "{jwk_escaped}";
        RSAPublicKey key = RSAKey.parse(jwkJson).toRSAPublicKey();
        return NimbusJwtDecoder.withPublicKey(key).build();
    }}
"""

    # Tailor jwtAuthenticationConverter()
    claims = model["converter_analysis"]["claims"]
    if claims:
        extract_blocks = []
        for c in claims:
            cname = c["claim"]
            has_colon = c["has_colon"]
            add_call = "authorities.add(new SimpleGrantedAuthority(raw))" if has_colon else "addRoleOrAuthority(authorities, raw)"
            if c["kind"] in ("list", "str"):
                extract_blocks.append(f'            extractStringOrList(jwt, "{cname}").forEach(raw -> {add_call});')
            elif c["kind"].startswith("map:"):
                skey = c["kind"].split(":", 1)[1]
                extract_blocks.append(f'            extractAuthoritiesMapClaim(jwt, "{skey}").forEach(raw -> {add_call});')
            elif c["kind"] == "scope":
                extract_blocks.append(f'            extractScopeClaim(jwt, "{cname}").forEach(s -> authorities.add(new SimpleGrantedAuthority("SCOPE_" + s)));')
        converter_body = "\n".join(extract_blocks)
        converter_comment = "// Tailored to JWT claims detected in exam inputs"
    else:
        converter_comment = "// Universal converter supporting roles, role, authorities (List<String>/List<Map>), and scope/scp"
        converter_body = """            extractStringOrList(jwt, "roles").forEach(raw -> addRoleOrAuthority(authorities, raw));
            extractStringOrList(jwt, "role").forEach(raw -> addRoleOrAuthority(authorities, raw));
            extractAuthoritiesMapClaim(jwt, "role").forEach(raw -> addRoleOrAuthority(authorities, raw));
            extractAuthoritiesMapClaim(jwt, "authority").forEach(raw -> addRoleOrAuthority(authorities, raw));
            extractStringOrList(jwt, "authorities").forEach(raw -> addRoleOrAuthority(authorities, raw));
            extractScopeClaim(jwt, "scope").forEach(s -> authorities.add(new SimpleGrantedAuthority("SCOPE_" + s)));
            extractScopeClaim(jwt, "scp").forEach(s -> authorities.add(new SimpleGrantedAuthority("SCOPE_" + s)));"""

    matchers_joined = "\n".join(matcher_lines)

    return f"""package {pkg}.configs;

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
{jwk_imports}
import java.io.IOException;
import java.util.Arrays;
import java.util.Collection;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Configuration
@EnableWebSecurity
@EnableMethodSecurity
public class SecurityConfig {{

    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) throws Exception {{
        AuthenticationEntryPoint entryPoint = jsonAuthenticationEntryPoint();
        AccessDeniedHandler deniedHandler = jsonAccessDeniedHandler();

        return http
                .headers(headers -> headers.frameOptions(frame -> frame.sameOrigin()))
                .csrf(csrf -> csrf.disable())
                .sessionManagement(session -> session
                        .sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(auth -> auth
{matchers_joined})
                .exceptionHandling(ex -> ex
                        .authenticationEntryPoint(entryPoint)
                        .accessDeniedHandler(deniedHandler))
                .oauth2ResourceServer(oauth2 -> oauth2
                        .authenticationEntryPoint(entryPoint)
                        .accessDeniedHandler(deniedHandler)
                        .jwt(jwt -> jwt.jwtAuthenticationConverter(jwtAuthenticationConverter())))
                .build();
    }}

    @Bean
    public AuthenticationEntryPoint jsonAuthenticationEntryPoint() {{
        return (request, response, authException) ->
                writeJsonError(request, response, HttpServletResponse.SC_UNAUTHORIZED,
                        {code_401}, authException.getMessage());
    }}

    @Bean
    public AccessDeniedHandler jsonAccessDeniedHandler() {{
        return (request, response, accessDeniedException) ->
                writeJsonError(request, response, HttpServletResponse.SC_FORBIDDEN,
                        {code_403}, accessDeniedException.getMessage());
    }}

    private void writeJsonError(
            HttpServletRequest request,
            HttpServletResponse response,
            int status,
            String codeOrError,
            String message) throws IOException {{
        response.setStatus(status);
        response.setContentType("application/json;charset=UTF-8");
        String body = String.format(
                {fmt_401},
                status,
                escapeJson(codeOrError),
                escapeJson(message != null && !message.isBlank() ? message : codeOrError),
                escapeJson(request.getRequestURI())
        );
        response.getWriter().write(body);
        response.getWriter().flush();
    }}

    private String escapeJson(String value) {{
        if (value == null) return "";
        return value.replace("\\\\", "\\\\\\\\")
                .replace("\\"", "\\\\\\"")
                .replace("\\n", "\\\\n")
                .replace("\\r", "\\\\r")
                .replace("\\t", "\\\\t");
    }}

    {converter_comment}
    @Bean
    public JwtAuthenticationConverter jwtAuthenticationConverter() {{
        JwtAuthenticationConverter converter = new JwtAuthenticationConverter();
        converter.setJwtGrantedAuthoritiesConverter(jwt -> {{
            Set<GrantedAuthority> authorities = new LinkedHashSet<>();
{converter_body}
            return List.copyOf(authorities);
        }});
        return converter;
    }}
{jwk_bean}
    private void addRoleOrAuthority(Set<GrantedAuthority> target, String raw) {{
        if (raw == null || raw.isBlank()) return;
        String trimmed = raw.trim();
        target.add(new SimpleGrantedAuthority(trimmed));
        if (!trimmed.startsWith("ROLE_") && !trimmed.contains(":")) {{
            target.add(new SimpleGrantedAuthority("ROLE_" + trimmed));
        }}
    }}

    private List<String> extractStringOrList(Jwt jwt, String claimName) {{
        Object claim = jwt.getClaim(claimName);
        if (claim instanceof String str) {{
            return Arrays.stream(str.split(","))
                    .map(String::trim).filter(s -> !s.isEmpty()).toList();
        }}
        if (claim instanceof Collection<?> col) {{
            return col.stream()
                    .filter(String.class::isInstance)
                    .map(String.class::cast)
                    .map(String::trim).filter(s -> !s.isEmpty()).toList();
        }}
        return List.of();
    }}

    private List<String> extractAuthoritiesMapClaim(Jwt jwt, String subKey) {{
        Object claim = jwt.getClaim("authorities");
        if (!(claim instanceof Collection<?> entries)) return List.of();
        return entries.stream()
                .map(entry -> {{
                    if (entry instanceof String s) return s;
                    if (entry instanceof Map<?, ?> map) {{
                        Object val = map.get(subKey);
                        if (val instanceof String vs) return vs;
                        Object alt = map.get("role");
                        if (alt instanceof String rs) return rs;
                        Object auth = map.get("authority");
                        if (auth instanceof String as) return as;
                    }}
                    return null;
                }})
                .filter(s -> s != null && !s.isBlank())
                .map(String::trim).toList();
    }}

    private List<String> extractScopeClaim(Jwt jwt, String claimName) {{
        Object claim = jwt.getClaim(claimName);
        if (claim instanceof String str) {{
            return Arrays.stream(str.split("\\\\s+"))
                    .map(String::trim).filter(s -> !s.isEmpty()).toList();
        }}
        if (claim instanceof Collection<?> col) {{
            return col.stream()
                    .filter(String.class::isInstance)
                    .map(String.class::cast)
                    .map(String::trim).filter(s -> !s.isEmpty()).toList();
        }}
        return List.of();
    }}
}}
"""


def _gen_error_response(model: dict[str, Any]) -> str:
    pkg = model["base_package"]
    return f"""package {pkg}.exceptions;

import java.util.List;

/**
 * Standard exam Error DTO. Supports both 4-arg (empty fieldErrors) and 5-arg construction.
 */
public record ErrorResponse(
        int status,
        String code,
        String message,
        String path,
        List<FieldErrorItem> fieldErrors
) {{
    public ErrorResponse {{
        fieldErrors = fieldErrors != null ? List.copyOf(fieldErrors) : List.of();
    }}

    public ErrorResponse(int status, String code, String message, String path) {{
        this(status, code, message, path, List.of());
    }}

    public record FieldErrorItem(String field, String message) {{}}
}}
"""


def _gen_global_exception_handler(model: dict[str, Any]) -> str:
    pkg = model["base_package"]
    codes_comment = ", ".join(sorted(model["error_codes"].keys())) or "INVALID_REQUEST, VALIDATION_ERROR"
    return f"""package {pkg}.exceptions;

import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.server.ResponseStatusException;

import java.util.List;

/**
 * Exam GlobalExceptionHandler.
 * Detected error codes from exam input: {codes_comment}
 *
 * IMPORTANT: Do NOT catch AccessDeniedException, AuthenticationException, or generic Exception.class here,
 * otherwise Spring Security's JSON 401/403 handlers in SecurityConfig will be bypassed!
 */
@RestControllerAdvice
public class GlobalExceptionHandler {{

    @ExceptionHandler(ResponseStatusException.class)
    public ResponseEntity<ErrorResponse> handleResponseStatus(ResponseStatusException ex, HttpServletRequest req) {{
        int status = ex.getStatusCode().value();
        HttpStatus resolved = HttpStatus.resolve(status);
        String code = resolved != null ? resolved.name() : "ERROR_" + status;
        String message = ex.getReason() != null ? ex.getReason() : code;
        return ResponseEntity.status(status)
                .contentType(MediaType.APPLICATION_JSON)
                .body(new ErrorResponse(status, code, message, req.getRequestURI()));
    }}

    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> handleValidation(MethodArgumentNotValidException ex, HttpServletRequest req) {{
        List<ErrorResponse.FieldErrorItem> items = ex.getBindingResult().getFieldErrors().stream()
                .map(fe -> new ErrorResponse.FieldErrorItem(
                        fe.getField(),
                        fe.getDefaultMessage() != null ? fe.getDefaultMessage() : "invalid value"))
                .toList();
        return ResponseEntity.badRequest()
                .contentType(MediaType.APPLICATION_JSON)
                .body(new ErrorResponse(400, "VALIDATION_ERROR", "Validation failed", req.getRequestURI(), items));
    }}

    @ExceptionHandler({{HttpMessageNotReadableException.class, MethodArgumentTypeMismatchException.class}})
    public ResponseEntity<ErrorResponse> handleBadRequest(Exception ex, HttpServletRequest req) {{
        return ResponseEntity.badRequest()
                .contentType(MediaType.APPLICATION_JSON)
                .body(new ErrorResponse(400, "INVALID_REQUEST", "Invalid request format or parameter", req.getRequestURI()));
    }}
}}
"""


def _guess_param_java_type(param: str) -> str:
    low = param.lower()
    if low.endswith("id") or low in ("stock", "ramgb", "storagegb"):
        return "Long"
    if "date" in low:
        return "LocalDate"
    if low.startswith(("min", "max")) or "price" in low or "total" in low or "amount" in low:
        return "BigDecimal"
    if low in ("active", "enabled") or low.startswith("is"):
        return "Boolean"
    if low.endswith(("es", "s")) and low not in ("status", "address", "keyword", "q"):
        return "List<String>"
    return "String"


def _gen_filtering_for_entity(entity: dict[str, Any], matched_params: dict[str, list[str]], base_pkg: str) -> tuple[str, str]:
    cls = entity["name"]
    epkg = entity["package"]
    target_pkg = f"{base_pkg}.filtering"
    num_types = {"BigDecimal", "Integer", "int", "Long", "long", "Double", "double", "Short", "short", "LocalDate", "LocalDateTime"}
    to_box = {"int": "Integer", "long": "Long", "double": "Double", "short": "Short", "boolean": "Boolean"}

    dto_fields: list[str] = []
    spec_methods: list[str] = []
    spec_calls: list[str] = []
    used_dto_names: set[str] = set()
    used_params: set[str] = set()
    string_fields: list[str] = []

    non_page_params = {k: v for k, v in matched_params.items() if k.lower() not in PAGINATION_PARAMS}

    for f in entity["fields"]:
        fname = f["name"]
        ftype = f["type"]
        boxed = to_box.get(ftype, ftype)
        rel = f["relation"]

        if rel in ("OneToMany", "ManyToMany") or boxed.startswith(("List<", "Set<", "Collection<")):
            continue
        if f["is_id"]:
            continue

        if rel in ("ManyToOne", "OneToOne"):
            param_name = f"{fname}Id"
            used_params.add(param_name.lower())
            if param_name not in used_dto_names:
                used_dto_names.add(param_name)
                dto_fields.append(f"    private Long {param_name};")
                mname = f"has{_cap(fname)}Id"
                spec_methods.append(
                    f"""    public static Specification<{cls}> {mname}(Long {param_name}) {{
        if ({param_name} == null) return null;
        return (root, query, cb) -> cb.equal(root.get("{fname}").get("id"), {param_name});
    }}"""
                )
                spec_calls.append(f"{mname}(filter.get{_cap(param_name)}())")
            continue

        cap_f = _cap(fname)
        if boxed == "String":
            string_fields.append(fname)
            used_params.add(fname.lower())
            if fname not in used_dto_names:
                used_dto_names.add(fname)
                dto_fields.append(f"    private String {fname};")
                spec_methods.append(
                    f"""    public static Specification<{cls}> has{cap_f}(String {fname}) {{
        if ({fname} == null || {fname}.isBlank()) return null;
        String pattern = "%" + {fname}.trim().toLowerCase() + "%";
        return (root, query, cb) -> cb.like(cb.lower(root.get("{fname}")), pattern);
    }}"""
                )
                spec_calls.append(f"has{cap_f}(filter.get{cap_f}())")

        elif boxed in num_types:
            # Check if discovered query params use a shorter suffix like minPrice/maxPrice for buyPrice
            min_name = f"min{cap_f}"
            max_name = f"max{cap_f}"
            matched_min = next((p for p in non_page_params if p.lower().startswith("min") and len(p) > 3 and fname.lower().endswith(p[3:].lower())), None)
            matched_max = next((p for p in non_page_params if p.lower().startswith("max") and len(p) > 3 and fname.lower().endswith(p[3:].lower())), None)
            if matched_min:
                min_name = _sanitize_java_ident(matched_min)
                used_params.add(matched_min.lower())
            if matched_max:
                max_name = _sanitize_java_ident(matched_max)
                used_params.add(matched_max.lower())

            if min_name not in used_dto_names and max_name not in used_dto_names:
                used_dto_names.update([min_name, max_name])
                note = f" // Mapped to entity field '{fname}'" if (matched_min or matched_max) else ""
                dto_fields.append(f"    private {boxed} {min_name};{note}")
                dto_fields.append(f"    private {boxed} {max_name};")
                mname = f"{fname}Between"
                spec_methods.append(
                    f"""    public static Specification<{cls}> {mname}({boxed} min, {boxed} max) {{
        if (min == null && max == null) return null;
        return (root, query, cb) -> {{
            if (min != null && max != null) return cb.between(root.get("{fname}"), min, max);
            if (min != null) return cb.greaterThanOrEqualTo(root.get("{fname}"), min);
            return cb.lessThanOrEqualTo(root.get("{fname}"), max);
        }};
    }}"""
                )
                spec_calls.append(f"{mname}(filter.get{_cap(min_name)}(), filter.get{_cap(max_name)}())")

        elif boxed == "Boolean":
            used_params.add(fname.lower())
            if fname not in used_dto_names:
                used_dto_names.add(fname)
                dto_fields.append(f"    private Boolean {fname};")
                spec_methods.append(
                    f"""    public static Specification<{cls}> is{cap_f}(Boolean {fname}) {{
        if ({fname} == null) return null;
        return (root, query, cb) -> cb.equal(root.get("{fname}"), {fname});
    }}"""
                )
                spec_calls.append(f"is{cap_f}(filter.get{cap_f}())")

    # Handle remaining discovered query params (e.g. keyword, custom filter params)
    for raw_p in sorted(non_page_params.keys()):
        p = _sanitize_java_ident(raw_p)
        if p.lower() in used_params or p in used_dto_names:
            continue
        if p.lower() in ("keyword", "q", "search"):
            used_dto_names.add(p)
            dto_fields.insert(0, f"    private String {p}; // Multi-field keyword search from exam spec")
            if string_fields:
                likes = ",\n                    ".join(f'cb.like(cb.lower(root.get("{sf}")), pattern)' for sf in string_fields[:4])
                spec_methods.insert(
                    0,
                    f"""    public static Specification<{cls}> has{_cap(p)}(String {p}) {{
        if ({p} == null || {p}.isBlank()) return null;
        String pattern = "%" + {p}.trim().toLowerCase() + "%";
        return (root, query, cb) -> cb.or(
                    {likes}
        );
    }}""",
                )
            else:
                spec_methods.insert(
                    0,
                    f"""    public static Specification<{cls}> has{_cap(p)}(String {p}) {{
        if ({p} == null || {p}.isBlank()) return null;
        // TODO: add cb.like predicates for target String columns
        return null;
    }}""",
                )
            spec_calls.insert(0, f"has{_cap(p)}(filter.get{_cap(p)}())")
        else:
            used_dto_names.add(p)
            jtype = _guess_param_java_type(p)
            dto_fields.append(f"    private {jtype} {p}; // From exam spec query param")
            mname = f"match{_cap(p)}"
            if jtype == "List<String>":
                spec_methods.append(
                    f"""    public static Specification<{cls}> {mname}(List<String> {p}) {{
        if ({p} == null || {p}.isEmpty()) return null;
        // TODO: verify entity field name for '{p}'
        return (root, query, cb) -> root.get("{p}").in({p});
    }}"""
                )
            else:
                spec_methods.append(
                    f"""    public static Specification<{cls}> {mname}({jtype} {p}) {{
        if ({p} == null) return null;
        // TODO: verify entity field name / predicate for '{p}'
        return (root, query, cb) -> cb.equal(root.get("{p}"), {p});
    }}"""
                )
            spec_calls.append(f"{mname}(filter.get{_cap(p)}())")

    entity_import = f"import {epkg}.{cls};\n" if (epkg and epkg != target_pkg) else ""
    calls_joined = ",\n                ".join(spec_calls) if spec_calls else "null"

    dto_code = f"""package {target_pkg};

import lombok.Getter;
import lombok.Setter;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

@Getter
@Setter
public class {cls}QueryDto {{
{chr(10).join(dto_fields) if dto_fields else "    // No filter fields inferred"}
}}
"""

    spec_code = f"""package {target_pkg};

{entity_import}import org.springframework.data.jpa.domain.Specification;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;
import java.util.Objects;
import java.util.stream.Stream;

public class {cls}Specifications {{

{chr(10) + chr(10).join(spec_methods) if spec_methods else ""}

    public static Specification<{cls}> fromFilter({cls}QueryDto filter) {{
        if (filter == null) return Specification.unrestricted();
        return Stream.of(
                {calls_joined}
        ).filter(Objects::nonNull).reduce(Specification.unrestricted(), Specification::and);
    }}
}}
"""
    return dto_code, spec_code


def _gen_fallback_filtering(query_params: dict[str, list[str]], base_pkg: str) -> tuple[str, str]:
    target_pkg = f"{base_pkg}.filtering"
    non_page = {k: v for k, v in query_params.items() if k.lower() not in PAGINATION_PARAMS}
    dto_fields: list[str] = []
    spec_methods: list[str] = []
    spec_calls: list[str] = []

    if not non_page:
        non_page = {"keyword": []}

    for raw_p in sorted(non_page.keys()):
        p = _sanitize_java_ident(raw_p)
        jtype = _guess_param_java_type(p)
        dto_fields.append(f"    private {jtype} {p};")
        mname = f"has{_cap(p)}"
        if jtype == "String":
            spec_methods.append(
                f"""    public static Specification<Object> {mname}(String {p}) {{
        if ({p} == null || {p}.isBlank()) return null;
        String pattern = "%" + {p}.trim().toLowerCase() + "%";
        return (root, query, cb) -> cb.like(cb.lower(root.get("{p}")), pattern);
    }}"""
            )
        elif jtype == "List<String>":
            spec_methods.append(
                f"""    public static Specification<Object> {mname}(List<String> {p}) {{
        if ({p} == null || {p}.isEmpty()) return null;
        return (root, query, cb) -> root.get("{p}").in({p});
    }}"""
            )
        elif p.startswith("min") and len(p) > 3:
            target_field = p[3].lower() + p[4:]
            spec_methods.append(
                f"""    public static Specification<Object> {mname}({jtype} {p}) {{
        if ({p} == null) return null;
        // TODO: verify entity field name '{target_field}'
        return (root, query, cb) -> cb.greaterThanOrEqualTo(root.get("{target_field}"), {p});
    }}"""
            )
        elif p.startswith("max") and len(p) > 3:
            target_field = p[3].lower() + p[4:]
            spec_methods.append(
                f"""    public static Specification<Object> {mname}({jtype} {p}) {{
        if ({p} == null) return null;
        // TODO: verify entity field name '{target_field}'
        return (root, query, cb) -> cb.lessThanOrEqualTo(root.get("{target_field}"), {p});
    }}"""
            )
        else:
            spec_methods.append(
                f"""    public static Specification<Object> {mname}({jtype} {p}) {{
        if ({p} == null) return null;
        return (root, query, cb) -> cb.equal(root.get("{p}"), {p});
    }}"""
            )
        spec_calls.append(f"{mname}(filter.get{_cap(p)}())")

    dto_code = f"""package {target_pkg};

import lombok.Getter;
import lombok.Setter;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

@Getter
@Setter
public class ExamFilterQueryDto {{
{chr(10).join(dto_fields)}
}}
"""

    spec_code = f"""package {target_pkg};

import org.springframework.data.jpa.domain.Specification;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import java.util.Objects;
import java.util.stream.Stream;

// TODO: Replace 'Object' with your @Entity class (e.g. Product, Order)
public class ExamFilterSpecifications {{

{chr(10).join(spec_methods)}

    public static Specification<Object> fromFilter(ExamFilterQueryDto filter) {{
        if (filter == null) return Specification.unrestricted();
        return Stream.of(
                {",".join(chr(10) + "                " + c for c in spec_calls).lstrip(",").lstrip()}
        ).filter(Objects::nonNull).reduce(Specification.unrestricted(), Specification::and);
    }}
}}
"""
    return dto_code, spec_code


def _gen_controller_stub(model: dict[str, Any]) -> str:
    pkg = model["base_package"]
    prefix = model["literal_prefixes"][0].rstrip("/") if len(model["literal_prefixes"]) == 1 else ""
    req_mapping = f'@RequestMapping("{prefix}")\n' if prefix else ""

    # Determine endpoints that restrict non-admin via 403
    restricted_keys = {(m, p) for (m, p, _, st) in model["security_rows"] if st == "403"}
    has_pageable = False
    used_param_types: set[str] = set()
    methods_code: list[str] = []
    used_method_names: set[str] = set()

    http_to_ann = {
        "GET": "@GetMapping",
        "POST": "@PostMapping",
        "PUT": "@PutMapping",
        "PATCH": "@PatchMapping",
        "DELETE": "@DeleteMapping",
    }

    endpoints = sorted(model["endpoint_statuses"].keys(), key=lambda x: (x[1], x[0]))
    if not endpoints:
        endpoints = [("GET", "/items"), ("POST", "/items")]

    for method, path in endpoints:
        if method not in http_to_ann:
            continue
        method_path = path
        if prefix and path.startswith(prefix):
            method_path = path[len(prefix) :] or "/"

        # Method name generation
        verb = {"GET": "get", "POST": "create", "PUT": "update", "PATCH": "patch", "DELETE": "delete"}[method]
        segs = [re.sub(r"[^A-Za-z0-9]", "", s) for s in method_path.strip("/").split("/") if s]
        base_name = verb + ("".join(_cap(s) for s in segs) if segs else "Root")
        mname = base_name
        idx = 2
        while mname in used_method_names:
            mname = f"{base_name}_{idx}"
            idx += 1
        used_method_names.add(mname)

        params_list: list[str] = []
        # Path variables
        for pv in re.findall(r"\{([^}]+)\}", method_path):
            pv_id = _sanitize_java_ident(pv)
            pv_type = "Long" if "id" in pv_id.lower() else "String"
            params_list.append(f"@PathVariable {pv_type} {pv_id}")

        # Query params for GET collection
        qmap = model["query_params_by_path"].get(path, {})
        if method == "GET" and "{" not in method_path:
            page_detected = any(k.lower() in PAGINATION_PARAMS for k in qmap) or model["pagination_mode"] is not None
            if page_detected:
                has_pageable = True
                params_list.append("Pageable pageable")
            for qp in sorted(k for k in qmap if k.lower() not in PAGINATION_PARAMS):
                qp_id = _sanitize_java_ident(qp)
                qp_type = _guess_param_java_type(qp_id)
                used_param_types.add(qp_type)
                params_list.append(f"@RequestParam(required = false) {qp_type} {qp_id}")

        if method in ("POST", "PUT", "PATCH"):
            params_list.append("@RequestBody Map<String, Object> body")

        ann = f'{http_to_ann[method]}("{method_path}")'
        sec_hint = '    // @PreAuthorize("hasRole(\'ADMIN\')") // Detected 403 in test/spec\n' if (method, path) in restricted_keys else ""

        if method == "DELETE":
            ret_stmt = "return ResponseEntity.noContent().build();"
        elif method == "POST":
            ret_stmt = 'return ResponseEntity.status(HttpStatus.CREATED).body(Map.of("todo", "implement create"));'
        else:
            ret_stmt = 'return ResponseEntity.ok(Map.of("todo", "implement ' + method + ' ' + method_path + '"));'

        sig_params = ", ".join(params_list)
        methods_code.append(
            f"""{sec_hint}    {ann}
    public ResponseEntity<?> {mname}({sig_params}) {{
        // TODO: delegate to Service + EntityRepository / DTO mapping
        {ret_stmt}
    }}"""
        )

    pageable_import = "import org.springframework.data.domain.Pageable;\n" if has_pageable else ""
    extra_java_imports = ""
    if "BigDecimal" in used_param_types:
        extra_java_imports += "import java.math.BigDecimal;\n"
    if "LocalDate" in used_param_types:
        extra_java_imports += "import java.time.LocalDate;\n"
    if "List<String>" in used_param_types:
        extra_java_imports += "import java.util.List;\n"
    return f"""package {pkg}.controllers;

{pageable_import}import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

{extra_java_imports}import java.util.Map;

@RestController
{req_mapping}public class ExamApiControllerStub {{

{chr(10) + chr(10).join(methods_code)}
}}
"""


def _gen_application_properties(model: dict[str, Any]) -> str:
    lines = [
        "# Auto-generated Spring Boot 4.2 properties from exam inputs",
        "server.port=${SERVER_PORT:8080}",
        "",
    ]
    pem_key = next((k for k in model["keys"] if k["kind"] == "PEM Public Key"), None)
    jwks_url = next((k for k in model["keys"] if k["kind"] == "JWKS URI"), None)
    if pem_key:
        lines.append(f"spring.security.oauth2.resourceserver.jwt.public-key-location={pem_key['prop_val']}")
        lines.append("spring.security.oauth2.resourceserver.jwt.jws-algorithms=RS256")
    elif jwks_url:
        lines.append(f"spring.security.oauth2.resourceserver.jwt.jwk-set-uri={jwks_url['prop_val']}")
        lines.append("spring.security.oauth2.resourceserver.jwt.jws-algorithms=RS256")
    elif model["jwts"] or model["dynamic_dicts"]:
        lines.append("# JWT detected — configure ONE of public-key-location, jwk-set-uri, or JwtDecoder @Bean:")
        lines.append("# spring.security.oauth2.resourceserver.jwt.public-key-location=classpath:public.pem")
        lines.append("# spring.security.oauth2.resourceserver.jwt.jws-algorithms=RS256")

    lines.extend(
        [
            "",
            "# If database column names use camelCase directly:",
            "# spring.jpa.hibernate.naming.physical-strategy=org.hibernate.boot.model.naming.PhysicalNamingStrategyStandardImpl",
        ]
    )

    if model["pagination_mode"] == "VIA_DTO":
        lines.extend(
            [
                "",
                "# IMPORTANT: VIA_DTO pagination detected in exam contract!",
                "# Add this annotation to your @SpringBootApplication class:",
                "# @EnableSpringDataWebSupport(pageSerializationMode = EnableSpringDataWebSupport.PageSerializationMode.VIA_DTO)",
            ]
        )
    return "\n".join(lines) + "\n"


def generate_java_files(model: dict[str, Any], out_dir: Path) -> list[Path]:
    written: list[Path] = []
    if model.get("empty"):
        return written

    def write_out(rel: str, content: str) -> None:
        dest = out_dir / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(content, encoding="utf-8")
        written.append(dest)

    write_out("configs/SecurityConfig.java", _gen_security_config(model))
    write_out("exceptions/ErrorResponse.java", _gen_error_response(model))
    write_out("exceptions/GlobalExceptionHandler.java", _gen_global_exception_handler(model))
    write_out("controllers/ExamApiControllerStub.java", _gen_controller_stub(model))
    write_out("application-exam-generated.properties", _gen_application_properties(model))

    # Generate QueryDto & Specifications matched per Entity (or fallback)
    if model["entities"]:
        # Match entities with >= 2 non-id filterable fields
        filter_entities = [
            e for e in model["entities"]
            if sum(1 for f in e["fields"] if not f["is_id"] and f["relation"] not in ("OneToMany", "ManyToMany")) >= 2
        ]
        if not filter_entities:
            filter_entities = model["entities"]

        for e in filter_entities:
            ename_low = e["name"].lower()
            matched: dict[str, list[str]] = {}
            for ppath, pdict in model["query_params_by_path"].items():
                if ename_low in ppath.lower() or f"{ename_low}s" in ppath.lower():
                    for k, v in pdict.items():
                        matched.setdefault(k, v)
            if not matched and len(filter_entities) == 1:
                matched = model["query_params"]
            dto_code, spec_code = _gen_filtering_for_entity(e, matched, model["base_package"])
            write_out(f"filtering/{e['name']}QueryDto.java", dto_code)
            write_out(f"filtering/{e['name']}Specifications.java", spec_code)
    else:
        dto_code, spec_code = _gen_fallback_filtering(model["query_params"], model["base_package"])
        write_out("filtering/ExamFilterQueryDto.java", dto_code)
        write_out("filtering/ExamFilterSpecifications.java", spec_code)

    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Format-agnostic exam test/spec inspector and Spring Boot 4.2 Java starter generator."
    )
    parser.add_argument("paths", nargs="+", help="File(s) or directory paths to scan")
    parser.add_argument("--gen-java", metavar="OUT_DIR", help="Write generated Spring Boot .java files to OUT_DIR")
    parser.add_argument("--package", dest="pkg", help="Override target base Java package (default: auto-detected)")
    parser.add_argument("--out", help="Optional path to save the markdown analysis summary")
    args = parser.parse_args(argv)

    model = collect_exam_model(args.paths, forced_package=args.pkg)
    report = render_report(model)
    print(report)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(report, encoding="utf-8")
        print(f"\n[Saved report to {out_path.resolve()}]")

    if args.gen_java and not model.get("empty"):
        gen_dir = Path(args.gen_java)
        written = generate_java_files(model, gen_dir)
        print(f"\n[Generated {len(written)} Spring Boot starter files in {gen_dir.resolve()}]")
        for wf in written:
            print(f"  + {wf.relative_to(gen_dir)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
