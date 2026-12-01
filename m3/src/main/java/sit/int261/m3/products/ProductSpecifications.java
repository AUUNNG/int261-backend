package sit.int261.m3.products;

import org.springframework.data.jpa.domain.Specification;

import java.math.BigDecimal;
import java.util.List;
import java.util.Objects;
import java.util.stream.Stream;

public class ProductSpecifications {

    // ค้นหาคำจากชื่อหรือคำอธิบายสินค้าแบบไม่สนตัวพิมพ์เล็ก/ใหญ่ (LIKE %keyword%)
    public static Specification<Product> hasKeyword(String keyword) {
        if (keyword == null || keyword.isBlank()) {
            return null;
        }
        String pattern = "%" + keyword.trim().toLowerCase() + "%";
        return (root, query, cb) -> cb.or(
                cb.like(cb.lower(root.get("productName")), pattern),
                cb.like(cb.lower(root.get("productDescription")), pattern)
        );
    }

    public static Specification<Product> hasProductLine(String productLine) {
        if (productLine == null || productLine.isBlank()) {
            return null;
        }
        return (root, query, cb) ->
                cb.equal(cb.lower(root.get("productLine")), productLine.trim().toLowerCase());
    }

    // กรองหมวดหมู่หลายค่าพร้อมกันด้วย SQL IN (...) เช่น ?productLines=Classic Cars&productLines=Motorcycles
    public static Specification<Product> inProductLines(List<String> productLines) {
        if (productLines == null || productLines.isEmpty()) {
            return null;
        }
        List<String> normalized = productLines.stream()
                .filter(Objects::nonNull)
                .map(String::trim)
                .filter(s -> !s.isEmpty())
                .map(String::toLowerCase)
                .toList();
        if (normalized.isEmpty()) {
            return null;
        }
        return (root, query, cb) -> cb.lower(root.get("productLine")).in(normalized);
    }

    public static Specification<Product> priceBetween(BigDecimal min, BigDecimal max) {
        if (min == null && max == null) {
            return null;
        }
        return (root, query, cb) -> {
            if (min != null && max != null) {
                return cb.between(root.get("buyPrice"), min, max);
            }
            if (min != null) {
                return cb.greaterThanOrEqualTo(root.get("buyPrice"), min);
            }
            return cb.lessThanOrEqualTo(root.get("buyPrice"), max);
        };
    }

    public static Specification<Product> stockBetween(Short min, Short max) {
        if (min == null && max == null) {
            return null;
        }
        return (root, query, cb) -> {
            if (min != null && max != null) {
                return cb.between(root.get("quantityInStock"), min, max);
            }
            if (min != null) {
                return cb.greaterThanOrEqualTo(root.get("quantityInStock"), min);
            }
            return cb.lessThanOrEqualTo(root.get("quantityInStock"), max);
        };
    }

    // รวม Specification ย่อยทั้งหมดเข้าด้วยกันแบบปลอดภัย (กรอง null ออกก่อนเพื่อไม่ให้ Spring Data JPA 4 โยน error)
    public static Specification<Product> fromFilter(ProductQueryDto filter) {
        if (filter == null) {
            return Specification.unrestricted();
        }
        return Stream.of(
                        hasKeyword(filter.getKeyword()),
                        hasProductLine(filter.getProductLine()),
                        inProductLines(filter.getProductLines()),
                        priceBetween(filter.getMinPrice(), filter.getMaxPrice()),
                        stockBetween(filter.getMinStock(), filter.getMaxStock())
                )
                .filter(Objects::nonNull)
                .reduce(Specification.unrestricted(), Specification::and);
    }
}
