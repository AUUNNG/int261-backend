package sit.int261.classicmodelapi.products;

import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.stereotype.Service;

import java.util.List;

@Service
class ProductService {
    private final ProductRepository productRepository;

    public ProductService(ProductRepository productRepository) {
        this.productRepository = productRepository;
    }

    public List<Product> findAll(ProductQueryDto filters, Pageable pageable) {
        Specification<Product> spec = ProductSpecifications.createSpecFrom(filters);
        return productRepository.findAll(spec, pageable).getContent();
    }
}
