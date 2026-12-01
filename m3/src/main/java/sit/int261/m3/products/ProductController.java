package sit.int261.m3.products;

import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;
import org.springframework.http.HttpStatus;
import org.springframework.security.access.prepost.PreAuthorize;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

import java.security.Principal;
import java.util.Map;

@RestController
@RequestMapping("/api/products")
@RequiredArgsConstructor
public class ProductController {

    private final ProductService productService;

    @GetMapping
    public Page<Product> getProducts(
            @ModelAttribute ProductQueryDto filter,
            @PageableDefault(size = 10, sort = "productName") Pageable pageable) {
        return productService.findAll(filter, pageable);
    }

    @GetMapping("/admin-only")
    public Map<String, Object> adminOnly(@AuthenticationPrincipal Jwt jwt) {
        // แบบที่ 0 (ใช้อยู่): @AuthenticationPrincipal Jwt jwt -> ดึงทุก claim ได้สะดวก
        // แบบที่ 1: Principal principal (รับเป็น parameter) -> principal.getName() ได้ค่า sub
        // แบบที่ 2: Authentication auth (รับเป็น parameter) -> auth.getName(), auth.getAuthorities()
        // แบบที่ 3: ดึงจาก SecurityContextHolder (ใช้ใน Service ได้โดยไม่ต้องส่งต่อจาก Controller)
        //   Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        //   String username = auth.getName();

        return Map.of(
                "message", "Welcome ADMIN!",
                "username", jwt.getSubject(),
                "roles", jwt.getClaimAsStringList("roles")
        );
    }

    // ตัวอย่างเช็กสิทธิ์แบบ hasAuthority("product:read") (กำหนดไว้ใน SecurityConfig)
    @GetMapping("/read-authority")
    public Map<String, Object> readAuthority(Authentication auth) {
        return Map.of(
                "message", "Has product:read authority",
                "user", auth.getName()
        );
    }

    // ตัวอย่าง Method-level Security ด้วย @PreAuthorize (ต้องเปิด @EnableMethodSecurity ใน SecurityConfig)
    @PreAuthorize("hasRole('ADMIN') or hasAuthority('product:write')")
    @GetMapping("/manage")
    public Map<String, Object> manage(Authentication auth) {
        return Map.of(
                "message", "Manage access granted",
                "user", auth.getName()
        );
    }

    // ตัวอย่าง C.2: เช็ก Ownership (เจ้าของข้อมูลหรือ ADMIN เท่านั้นที่เข้าถึงได้)
    @GetMapping("/owners/{ownerUsername}")
    public Map<String, Object> getByOwner(
            @PathVariable String ownerUsername,
            Authentication auth) {
        boolean isAdmin = auth.getAuthorities().stream()
                .anyMatch(a -> a.getAuthority().equals("ROLE_ADMIN"));
        boolean isOwner = auth.getName().equals(ownerUsername);

        if (!isAdmin && !isOwner) {
            throw new ResponseStatusException(HttpStatus.FORBIDDEN, "Not allowed");
        }
        return Map.of(
                "requestedOwner", ownerUsername,
                "currentUser", auth.getName(),
                "isAdmin", isAdmin
        );
    }

    /*
    // --- ตัวอย่างแยกแบบ 1 และ 2 เผื่อก๊อปไปใช้ ---
    @GetMapping("/me-principal")
    public String me1(Principal principal) {
        return principal.getName(); // ได้ค่า sub ใน JWT
    }

    @GetMapping("/me-auth")
    public Map<String, Object> me2(Authentication auth) {
        Authentication fromHolder = SecurityContextHolder.getContext().getAuthentication();
        return Map.of("name", auth.getName(), "authorities", fromHolder.getAuthorities());
    }
    */
}
