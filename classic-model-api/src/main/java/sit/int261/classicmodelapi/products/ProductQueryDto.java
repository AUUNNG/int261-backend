package sit.int261.classicmodelapi.products;

import lombok.Getter;
import lombok.Setter;

import java.math.BigDecimal;

@Getter @Setter
public class ProductQueryDto {
    private String keyword;
    private String productLine;
    private String category;
    private BigDecimal minPrice;
    private BigDecimal maxPrice;
    private BigDecimal minStock;
    private BigDecimal maxStock;
}
