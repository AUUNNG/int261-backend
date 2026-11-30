package sit.int261.classicmodelapi.products;

import org.springframework.data.domain.Pageable;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/products")
class ProductController {
    private ProductService productService;
    public ProductController(ProductService productService) {
        this.productService = productService;
    }

    @GetMapping
    public ResponseEntity<?> getProducts(Pageable pageable, @ModelAttribute ProductQueryDto filters) {
        return ResponseEntity.ok().body(productService.findAll(filters, pageable));
    }
}
