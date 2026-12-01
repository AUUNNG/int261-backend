package exam.mobile.s67130500109.dtos;

import exam.mobile.s67130500109.configs.RequestParsingUtils;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import lombok.Data;

import java.util.List;

@Data
public class OrderRequest {
    @NotNull
    @Positive
    private Long customerId;

    @NotEmpty
    private List<@NotNull @Valid OrderItemRequest> items;

    public void setCustomerId(Object customerId) {
        this.customerId = RequestParsingUtils.toStrictLong(customerId, "customerId");
    }
}
