import os
import re
import sys


def main():
    if len(sys.argv) < 2:
        print("Usage: py gen_spec.py <path_to_Entity.java>")
        sys.exit(1)

    path = sys.argv[1]
    with open(path, "r", encoding="utf-8") as f:
        src = f.read()

    pkg_m = re.search(r"package\s+([\w.]+);", src)
    cls_m = re.search(r"public\s+class\s+(\w+)", src)
    if not cls_m:
        print("Could not find 'public class <Name>' in", path)
        sys.exit(1)

    pkg = pkg_m.group(1) if pkg_m else "com.example"
    entity = cls_m.group(1)

    fields = re.findall(r"private\s+([\w<>]+)\s+(\w+)\s*;", src)
    num_types = {"BigDecimal", "Integer", "int", "Long", "long", "Double", "double", "Short", "short", "LocalDate", "LocalDateTime"}

    dto_fields = []
    spec_methods = []
    spec_calls = []

    for ftype, fname in fields:
        cap = fname[0].upper() + fname[1:]
        if ftype == "String":
            dto_fields.append(f"    private String {fname};")
            spec_methods.append(f"""    public static Specification<{entity}> has{cap}(String {fname}) {{
        if ({fname} == null || {fname}.isBlank()) return null;
        String pattern = "%" + {fname}.trim().toLowerCase() + "%";
        return (root, query, cb) -> cb.like(cb.lower(root.get("{fname}")), pattern);
    }}""")
            spec_calls.append(f"has{cap}(filter.get{cap}())")
        elif ftype in num_types:
            dto_fields.append(f"    private {ftype} min{cap};")
            dto_fields.append(f"    private {ftype} max{cap};")
            spec_methods.append(f"""    public static Specification<{entity}> {fname}Between({ftype} min, {ftype} max) {{
        if (min == null && max == null) return null;
        return (root, query, cb) -> {{
            if (min != null && max != null) return cb.between(root.get("{fname}"), min, max);
            if (min != null) return cb.greaterThanOrEqualTo(root.get("{fname}"), min);
            return cb.lessThanOrEqualTo(root.get("{fname}"), max);
        }};
    }}""")
            spec_calls.append(f"{fname}Between(filter.getMin{cap}(), filter.getMax{cap}())")
        elif ftype in {"Boolean", "boolean"}:
            dto_fields.append(f"    private Boolean {fname};")
            spec_methods.append(f"""    public static Specification<{entity}> is{cap}(Boolean {fname}) {{
        if ({fname} == null) return null;
        return (root, query, cb) -> cb.equal(root.get("{fname}"), {fname});
    }}""")
            spec_calls.append(f"is{cap}(filter.get{cap}())")

    print(f"// === 1. {entity}QueryDto.java ===")
    print(f"package {pkg};\n\nimport lombok.Getter;\nimport lombok.Setter;\nimport java.math.BigDecimal;\nimport java.time.LocalDate;\n\n@Getter\n@Setter\npublic class {entity}QueryDto {{")
    print("\n".join(dto_fields))
    print("}\n")

    print(f"// === 2. {entity}Specifications.java ===")
    print(f"package {pkg};\n\nimport org.springframework.data.jpa.domain.Specification;\nimport java.math.BigDecimal;\nimport java.time.LocalDate;\nimport java.util.Objects;\nimport java.util.stream.Stream;\n\npublic class {entity}Specifications {{")
    print("\n\n".join(spec_methods))
    calls_joined = ",\n                ".join(spec_calls)
    print(f"""
    public static Specification<{entity}> fromFilter({entity}QueryDto filter) {{
        if (filter == null) return Specification.unrestricted();
        return Stream.of(
                {calls_joined}
        ).filter(Objects::nonNull).reduce(Specification.unrestricted(), Specification::and);
    }}
}}""")


if __name__ == "__main__":
    main()
