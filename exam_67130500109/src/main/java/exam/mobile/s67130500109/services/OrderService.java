package exam.mobile.s67130500109.services;

import exam.mobile.s67130500109.dtos.*;
import exam.mobile.s67130500109.entities.Customer;
import exam.mobile.s67130500109.entities.OrderDetail;
import exam.mobile.s67130500109.entities.Product;
import exam.mobile.s67130500109.entities.ShopOrder;
import exam.mobile.s67130500109.exceptions.*;
import exam.mobile.s67130500109.repositories.CustomerRepository;
import exam.mobile.s67130500109.repositories.ProductRepository;
import exam.mobile.s67130500109.repositories.ShopOrderRepository;
import jakarta.persistence.EntityManager;
import jakarta.persistence.criteria.Predicate;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.math.RoundingMode;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

@Service
public class OrderService {
    private final ShopOrderRepository shopOrderRepository;
    private final CustomerRepository customerRepository;
    private final ProductRepository productRepository;
    private final EntityManager entityManager;

    public OrderService(
            ShopOrderRepository shopOrderRepository,
            CustomerRepository customerRepository,
            ProductRepository productRepository,
            EntityManager entityManager) {
        this.shopOrderRepository = shopOrderRepository;
        this.customerRepository = customerRepository;
        this.productRepository = productRepository;
        this.entityManager = entityManager;
    }

    @Transactional(readOnly = true)
    public List<OrderResponse> getOrders(Long customerId, BigDecimal minTotal, BigDecimal maxTotal) {
        Specification<ShopOrder> spec = (root, query, cb) -> {
            List<Predicate> predicates = new ArrayList<>();
            if (customerId != null) {
                predicates.add(cb.equal(root.get("customer").get("id"), customerId));
            }
            if (minTotal != null) {
                predicates.add(cb.greaterThanOrEqualTo(root.get("total"), minTotal));
            }
            if (maxTotal != null) {
                predicates.add(cb.lessThanOrEqualTo(root.get("total"), maxTotal));
            }
            return cb.and(predicates.toArray(Predicate[]::new));
        };
        return shopOrderRepository.findAll(spec, Sort.by(Sort.Direction.ASC, "id")).stream()
                .map(this::toOrderResponse)
                .toList();
    }

    @Transactional(readOnly = true)
    public OrderResponse getOrder(Long id) {
        ShopOrder order = findOrderOrThrow(id);
        return toOrderResponse(order);
    }

    @Transactional
    public OrderResponse createOrder(OrderRequest request) {
        ShopOrder order = new ShopOrder();
        return saveOrderWithItems(order, request, false);
    }

    @Transactional
    public OrderResponse updateOrder(Long id, OrderRequest request) {
        ShopOrder order = findOrderOrThrow(id);
        return saveOrderWithItems(order, request, true);
    }

    @Transactional
    public void deleteOrder(Long id) {
        if (!shopOrderRepository.existsById(id)) {
            throw new OrderNotFoundException("Order not found for id " + id);
        }
        shopOrderRepository.deleteById(id);
    }

    private ShopOrder findOrderOrThrow(Long id) {
        return shopOrderRepository.findById(id)
                .orElseThrow(() -> new OrderNotFoundException("Order not found for id " + id));
    }

    private OrderResponse saveOrderWithItems(ShopOrder order, OrderRequest request, boolean replaceExisting) {
        Set<Long> seenProductIds = new HashSet<>();
        for (OrderItemRequest item : request.getItems()) {
            if (!seenProductIds.add(item.getProductId())) {
                throw new InvalidRequestException("Duplicate productId in order items: " + item.getProductId());
            }
        }

        Customer customer = customerRepository.findById(request.getCustomerId())
                .orElseThrow(() -> new CustomerNotFoundException("Customer not found for id " + request.getCustomerId()));

        List<OrderDetail> newDetails = new ArrayList<>();
        BigDecimal total = BigDecimal.ZERO;
        for (OrderItemRequest item : request.getItems()) {
            Product product = productRepository.findById(item.getProductId())
                    .orElseThrow(() -> new ProductNotFoundException("Product not found for id " + item.getProductId()));
            if (!product.isActive()) {
                throw new ProductInactiveException("Product is inactive for id " + item.getProductId());
            }
            BigDecimal lineTotal = product.getUnitPrice()
                    .multiply(BigDecimal.valueOf(item.getQuantity()));
            total = total.add(lineTotal);

            OrderDetail detail = new OrderDetail();
            detail.setOrder(order);
            detail.setProduct(product);
            detail.setQuantity(item.getQuantity());
            detail.setUnitPrice(product.getUnitPrice());
            newDetails.add(detail);
        }

        if (replaceExisting) {
            // Flush orphan removals before inserting new rows so UNIQUE(order_id, product_id) does not collide.
            order.getDetails().clear();
            entityManager.flush();
        }

        order.setCustomer(customer);
        order.setTotal(total.setScale(2, RoundingMode.HALF_UP));
        order.getDetails().addAll(newDetails);

        ShopOrder saved = shopOrderRepository.save(order);
        return toOrderResponse(saved);
    }

    private OrderResponse toOrderResponse(ShopOrder order) {
        Customer customer = order.getCustomer();
        CustomerResponse customerDto = new CustomerResponse(
                customer.getId(),
                customer.getName(),
                customer.getEmail(),
                customer.getPhone(),
                customer.getAddress()
        );
        List<OrderItemResponse> itemDtos = order.getDetails().stream()
                .map(detail -> {
                    Product product = detail.getProduct();
                    BigDecimal lineTotal = detail.getUnitPrice()
                            .multiply(BigDecimal.valueOf(detail.getQuantity()))
                            .setScale(2, RoundingMode.HALF_UP);
                    return new OrderItemResponse(
                            detail.getId(),
                            product.getId(),
                            product.getSku(),
                            product.getName(),
                            product.getBrand(),
                            detail.getQuantity(),
                            detail.getUnitPrice(),
                            lineTotal
                    );
                })
                .toList();
        return new OrderResponse(order.getId(), customerDto, itemDtos, order.getTotal());
    }
}
