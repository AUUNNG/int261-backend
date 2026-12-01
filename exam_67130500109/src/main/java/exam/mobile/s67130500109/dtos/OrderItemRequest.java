package exam.mobile.s67130500109.dtos;

import exam.mobile.s67130500109.configs.RequestParsingUtils;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import lombok.Data;

@Data
public class OrderItemRequest {
    @NotNull
    @Positive
    private Long productId;

    @NotNull
    @Min(1)
    @Max(20)
    private Integer quantity;

    public void setProductId(Object productId) {
        this.productId = RequestParsingUtils.toStrictLong(productId, "productId");
    }

    public void setQuantity(Object quantity) {
        this.quantity = RequestParsingUtils.toStrictInteger(quantity, "quantity");
    }
}
