package sit.int261.m3.products;

import lombok.Getter;
import lombok.Setter;

import java.math.BigDecimal;
import java.util.List;

@Getter
@Setter
public class ProductQueryDto {
    private String keyword;
    private String productLine;
    private List<String> productLines;
    private BigDecimal minPrice;
    private BigDecimal maxPrice;
    private Short minStock;
    private Short maxStock;
}
