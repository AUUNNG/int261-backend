package sit.int261.m3.orders;

import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;
import org.springframework.security.core.Authentication;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

// Controller สำหรับค้นหา Order แบบ Dynamic Filter + Pagination + กรองสิทธิ์ตาม Token
@RestController
@RequestMapping("/api/orders")
@RequiredArgsConstructor
public class OrderController {

    private final OrderService orderService;

    @GetMapping
    public Page<Order> getOrders(
            @ModelAttribute OrderQueryDto filter,
            @PageableDefault(size = 10, sort = "orderDate") Pageable pageable,
            Authentication auth) {
        return orderService.findAll(filter, pageable, auth);
    }
}
