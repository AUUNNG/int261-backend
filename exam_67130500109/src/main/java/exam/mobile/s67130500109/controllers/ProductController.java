package exam.mobile.s67130500109.controllers;

import exam.mobile.s67130500109.repositories.ProductRepository;
import org.springframework.web.bind.annotation.*;
import org.springframework.data.domain.Sort;

import java.util.List;
import java.math.BigDecimal;

@RestController
@RequestMapping("/api/v1/${exam.student-id}/products")
public class ProductController {
    private final ProductRepository products;

    public ProductController(ProductRepository products) {
        this.products = products;
    }

    public record ProductResponse(
            Long id, String sku, String name,
            String brand, BigDecimal unitPrice, boolean active) {
    }

    @GetMapping
    public List<ProductResponse> all() {
        return products.findAll(Sort.by("id")).stream().map(p ->
                new ProductResponse(p.getId(), p.getSku(), p.getName(),
                        p.getBrand(), p.getUnitPrice(),
                        p.isActive())).toList();
    }
}
