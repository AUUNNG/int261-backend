package exam.mobile.s67130500109.dtos;

import exam.mobile.s67130500109.configs.RequestParsingUtils;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import lombok.Data;

@Data
public class CustomerRequest {
    @NotNull
    @Size(min = 1, max = 100)
    private String name;

    @NotNull
    @Size(max = 120)
    @Pattern(regexp = "[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}")
    private String email;

    @NotNull
    @Pattern(regexp = "0[0-9]{9}")
    private String phone;

    @Size(max = 255)
    private String address;

    public void setName(Object name) {
        this.name = RequestParsingUtils.toTrimmedString(name, "name");
    }

    public void setEmail(Object email) {
        String trimmed = RequestParsingUtils.toTrimmedString(email, "email");
        this.email = trimmed == null ? null : trimmed.toLowerCase();
    }

    public void setPhone(Object phone) {
        this.phone = RequestParsingUtils.toTrimmedString(phone, "phone");
    }

    public void setAddress(Object address) {
        this.address = RequestParsingUtils.toStringOrNull(address, "address");
    }
}
