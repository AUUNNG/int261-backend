package sit.int261.m3;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.http.HttpStatus;
import org.springframework.web.server.ResponseStatusException;
import sit.int261.m3.orders.Order;
import sit.int261.m3.orders.OrderQueryDto;
import sit.int261.m3.orders.OrderService;
import sit.int261.m3.products.Product;
import sit.int261.m3.products.ProductQueryDto;
import sit.int261.m3.products.ProductService;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest
class M3ApplicationTests {

    @Autowired
    private ProductService productService;

    @Autowired
    private OrderService orderService;

    @Test
    void contextLoads() {
    }

    @Test
    void findAllWithoutFilterReturnsProducts() {
        Page<Product> page = productService.findAll(new ProductQueryDto(), PageRequest.of(0, 10));
        assertFalse(page.isEmpty());
    }

    @Test
    void findAllWithKeywordAndMinPriceFiltersCorrectly() {
        ProductQueryDto filter = new ProductQueryDto();
        filter.setKeyword("ford");
        filter.setMinPrice(new BigDecimal("50"));

        Page<Product> page = productService.findAll(filter, PageRequest.of(0, 10));
        assertFalse(page.isEmpty());
        assertTrue(page.getContent().stream()
                .allMatch(p -> p.getBuyPrice().compareTo(new BigDecimal("50")) >= 0));
    }

    @Test
    void findAllWithProductLinesInAndStockRangeFiltersCorrectly() {
        ProductQueryDto filter = new ProductQueryDto();
        filter.setProductLines(List.of("Classic Cars", "Motorcycles"));
        filter.setMinStock((short) 1000);
        filter.setMaxStock((short) 5000);

        Page<Product> page = productService.findAll(filter, PageRequest.of(0, 50));
        assertFalse(page.isEmpty());
        assertTrue(page.getContent().stream().allMatch(p ->
                (p.getProductLine().equalsIgnoreCase("Classic Cars")
                        || p.getProductLine().equalsIgnoreCase("Motorcycles"))
                        && p.getQuantityInStock() >= 1000
                        && p.getQuantityInStock() <= 5000));
    }

    @Test
    void findAllWithInvalidPriceRangeThrowsBadRequest() {
        ProductQueryDto filter = new ProductQueryDto();
        filter.setMinPrice(new BigDecimal("100"));
        filter.setMaxPrice(new BigDecimal("10"));

        ResponseStatusException ex = assertThrows(ResponseStatusException.class,
                () -> productService.findAll(filter, PageRequest.of(0, 10)));
        assertEquals(HttpStatus.BAD_REQUEST, ex.getStatusCode());
    }

    @Test
    void findOrdersWithJoinStatusAndDateRangeFiltersCorrectly() {
        OrderQueryDto filter = new OrderQueryDto();
        filter.setCountry("USA");
        filter.setStatuses(List.of("Shipped"));
        filter.setStartDate(LocalDate.of(2003, 1, 1));
        filter.setEndDate(LocalDate.of(2004, 12, 31));

        Page<Order> page = orderService.findAll(filter, PageRequest.of(0, 50), null);
        assertFalse(page.isEmpty());
        assertTrue(page.getContent().stream().allMatch(o ->
                "USA".equalsIgnoreCase(o.getCustomer().getCountry())
                        && "Shipped".equalsIgnoreCase(o.getStatus())
                        && !o.getOrderDate().isBefore(LocalDate.of(2003, 1, 1))
                        && !o.getOrderDate().isAfter(LocalDate.of(2004, 12, 31))));
    }
}
