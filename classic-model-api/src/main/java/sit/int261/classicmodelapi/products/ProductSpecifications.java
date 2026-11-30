package sit.int261.classicmodelapi.products;

import org.springframework.data.jpa.domain.Specification;

import java.math.BigDecimal;

public class ProductSpecifications {
        public static Specification<Product> hasNameLike (String keyword) {
            if (keyword == null || keyword.isBlank()) {
                return null;
            }
            String matched = "%" + keyword + "%";
            return (root, query, cb) -> cb.or(
                    cb.like(cb.lower(root.get("productName")), matched),
                    cb.like(cb.lower(root.get("productDescription")), matched)
            );
        }

    public static Specification<Product> hasCategory(String category) {
        return (root, query, cb) -> {
            if (category == null || category.isBlank()) return null;
            return cb.equal(root.get("category"), category);
        };
    }

    public static Specification<Product> priceBetween(BigDecimal min, BigDecimal max) {
        return (root, query, cb) -> {
            if (min == null && max == null)
                return null;
            if (min != null && max != null)
                return cb.between (root.get("price"), min, max);
            if (min != null)
                return cb.greaterThanOrEqualTo(root.get("price"), min);
            return cb.lessThanOrEqualTo(root.get("price"), max);
        };
    }

    public static Specification<Product> createSpecFrom (ProductQueryDto filterDto) {
        return hasNameLike(filterDto.getKeyword())
                .and(priceBetween (filterDto.getMinPrice(), filterDto.getMaxPrice()));
    }
}