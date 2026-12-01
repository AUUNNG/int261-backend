package sit.int261.m3.orders;

import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.Authentication;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

@Service
@RequiredArgsConstructor
public class OrderService {

    private final OrderRepository orderRepository;

    public Page<Order> findAll(OrderQueryDto filter, Pageable pageable, Authentication auth) {
        // ตรวจช่วงวันที่ไม่ให้ startDate มากกว่า endDate
        if (filter != null && filter.getStartDate() != null && filter.getEndDate() != null
                && filter.getStartDate().isAfter(filter.getEndDate())) {
            throw new ResponseStatusException(
                    HttpStatus.BAD_REQUEST, "startDate must not be after endDate");
        }

        Specification<Order> spec = OrderSpecifications.fromFilter(filter);

        // Role-based Data Scoping: ถ้าไม่ใช่ ADMIN และใน Token มี claim "customerNumber" ให้บังคับเห็นเฉพาะของตัวเอง
        if (auth != null && !isAdmin(auth) && auth.getPrincipal() instanceof Jwt jwt) {
            Object claim = jwt.getClaim("customerNumber");
            if (claim instanceof Number num) {
                spec = spec.and(OrderSpecifications.hasCustomerNumber(num.intValue()));
            }
        }

        return orderRepository.findAll(spec, pageable);
    }

    private boolean isAdmin(Authentication auth) {
        return auth.getAuthorities().stream()
                .anyMatch(a -> a.getAuthority().equals("ROLE_ADMIN"));
    }
}
