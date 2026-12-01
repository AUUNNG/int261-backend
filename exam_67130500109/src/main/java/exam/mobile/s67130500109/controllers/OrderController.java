package exam.mobile.s67130500109.controllers;

import exam.mobile.s67130500109.configs.RequestParsingUtils;
import exam.mobile.s67130500109.dtos.OrderRequest;
import exam.mobile.s67130500109.dtos.OrderResponse;
import exam.mobile.s67130500109.exceptions.InvalidRequestException;
import exam.mobile.s67130500109.services.OrderService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

import java.math.BigDecimal;
import java.net.URI;
import java.util.List;
import java.util.Set;

@RestController
@RequestMapping("/api/v1/${exam.student-id}/orders")
public class OrderController {
    private static final Set<String> ALLOWED_ORDER_FILTERS = Set.of("customerId", "minTotal", "maxTotal");

    private final OrderService orderService;

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    @GetMapping
    public ResponseEntity<List<OrderResponse>> getOrders(
            HttpServletRequest request,
            @RequestParam(required = false) String customerId,
            @RequestParam(required = false) String minTotal,
            @RequestParam(required = false) String maxTotal) {
        RequestParsingUtils.validateAllowedQueryParams(request, ALLOWED_ORDER_FILTERS);
        Long parsedCustomerId = customerId != null
                ? RequestParsingUtils.parsePositiveId(customerId, "customerId")
                : null;
        BigDecimal parsedMinTotal = minTotal != null
                ? RequestParsingUtils.parseNonNegativeDecimal(minTotal, "minTotal")
                : null;
        BigDecimal parsedMaxTotal = maxTotal != null
                ? RequestParsingUtils.parseNonNegativeDecimal(maxTotal, "maxTotal")
                : null;
        if (parsedMinTotal != null && parsedMaxTotal != null && parsedMaxTotal.compareTo(parsedMinTotal) < 0) {
            throw new InvalidRequestException("maxTotal must be greater than or equal to minTotal");
        }
        return ResponseEntity.ok(orderService.getOrders(parsedCustomerId, parsedMinTotal, parsedMaxTotal));
    }

    @GetMapping("/{id}")
    public ResponseEntity<OrderResponse> getOrder(@PathVariable String id, HttpServletRequest request) {
        RequestParsingUtils.validateAllowedQueryParams(request, Set.of());
        Long orderId = RequestParsingUtils.parsePositiveId(id, "order id");
        return ResponseEntity.ok(orderService.getOrder(orderId));
    }

    @PostMapping
    public ResponseEntity<OrderResponse> createOrder(@Valid @RequestBody OrderRequest orderRequest) {
        OrderResponse created = orderService.createOrder(orderRequest);
        URI location = ServletUriComponentsBuilder.fromCurrentRequestUri()
                .path("/{id}")
                .buildAndExpand(created.getId())
                .toUri();
        return ResponseEntity.created(location).body(created);
    }

    @PutMapping("/{id}")
    public ResponseEntity<OrderResponse> updateOrder(
            @PathVariable String id,
            @Valid @RequestBody OrderRequest orderRequest) {
        Long orderId = RequestParsingUtils.parsePositiveId(id, "order id");
        return ResponseEntity.ok(orderService.updateOrder(orderId, orderRequest));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteOrder(@PathVariable String id) {
        Long orderId = RequestParsingUtils.parsePositiveId(id, "order id");
        orderService.deleteOrder(orderId);
        return ResponseEntity.noContent().build();
    }
}
