package sit.int261.m3.products;

import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.domain.Specification;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.web.server.ResponseStatusException;

@Service
@RequiredArgsConstructor
public class ProductService {

    private final ProductRepository productRepository;

    public Page<Product> findAll(ProductQueryDto filter, Pageable pageable) {
        // ตรวจความถูกต้องของช่วงตัวเลขก่อนยิง Query (ถ้า min > max ให้คืน 400 Bad Request)
        if (filter != null) {
            if (filter.getMinPrice() != null && filter.getMaxPrice() != null
                    && filter.getMinPrice().compareTo(filter.getMaxPrice()) > 0) {
                throw new ResponseStatusException(
                        HttpStatus.BAD_REQUEST, "minPrice must not exceed maxPrice");
            }
            if (filter.getMinStock() != null && filter.getMaxStock() != null
                    && filter.getMinStock() > filter.getMaxStock()) {
                throw new ResponseStatusException(
                        HttpStatus.BAD_REQUEST, "minStock must not exceed maxStock");
            }
        }
        Specification<Product> spec = ProductSpecifications.fromFilter(filter);
        return productRepository.findAll(spec, pageable);
    }
}
