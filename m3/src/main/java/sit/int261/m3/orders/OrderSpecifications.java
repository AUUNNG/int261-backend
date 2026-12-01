package sit.int261.m3.orders;

import org.springframework.data.jpa.domain.Specification;

import java.time.LocalDate;
import java.util.List;
import java.util.Objects;
import java.util.stream.Stream;

public class OrderSpecifications {

    // กรองสถานะ Order หลายค่าพร้อมกัน (IN)
    public static Specification<Order> hasStatuses(List<String> statuses) {
        if (statuses == null || statuses.isEmpty()) {
            return null;
        }
        List<String> normalized = statuses.stream()
                .filter(Objects::nonNull)
                .map(String::trim)
                .filter(s -> !s.isEmpty())
                .map(String::toLowerCase)
                .toList();
        if (normalized.isEmpty()) {
            return null;
        }
        return (root, query, cb) -> cb.lower(root.get("status")).in(normalized);
    }

    // กรองช่วงวันที่สั่งซื้อ (between / >= / <=)
    public static Specification<Order> orderDateBetween(LocalDate start, LocalDate end) {
        if (start == null && end == null) {
            return null;
        }
        return (root, query, cb) -> {
            if (start != null && end != null) {
                return cb.between(root.get("orderDate"), start, end);
            }
            if (start != null) {
                return cb.greaterThanOrEqualTo(root.get("orderDate"), start);
            }
            return cb.lessThanOrEqualTo(root.get("orderDate"), end);
        };
    }

    // ตัวอย่าง JOIN ข้ามตาราง: กรอง Order จากประเทศของ Customer (orders -> customers.country)
    public static Specification<Order> hasCustomerCountry(String country) {
        if (country == null || country.isBlank()) {
            return null;
        }
        return (root, query, cb) -> cb.equal(
                cb.lower(root.join("customer").get("country")),
                country.trim().toLowerCase()
        );
    }

    public static Specification<Order> hasCustomerNumber(Integer customerNumber) {
        if (customerNumber == null) {
            return null;
        }
        return (root, query, cb) ->
                cb.equal(root.get("customer").get("customerNumber"), customerNumber);
    }

    // รวม Specification ทั้งหมดแบบ null-safe
    public static Specification<Order> fromFilter(OrderQueryDto filter) {
        if (filter == null) {
            return Specification.unrestricted();
        }
        return Stream.of(
                        hasStatuses(filter.getStatuses()),
                        orderDateBetween(filter.getStartDate(), filter.getEndDate()),
                        hasCustomerCountry(filter.getCountry()),
                        hasCustomerNumber(filter.getCustomerNumber())
                )
                .filter(Objects::nonNull)
                .reduce(Specification.unrestricted(), Specification::and);
    }
}
