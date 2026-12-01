package exam.mobile.s67130500109.dtos;

import lombok.AllArgsConstructor;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

import java.math.BigDecimal;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
public class OrderItemResponse {
    private Long id;
    private Long productId;
    private String sku;
    private String name;
    private String brand;
    private Integer quantity;
    private BigDecimal unitPrice;
    private BigDecimal lineTotal;
}
