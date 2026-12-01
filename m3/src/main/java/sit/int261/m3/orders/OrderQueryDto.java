package sit.int261.m3.orders;

import lombok.Getter;
import lombok.Setter;

import java.time.LocalDate;
import java.util.List;

@Getter
@Setter
public class OrderQueryDto {
    private List<String> statuses;
    private LocalDate startDate;
    private LocalDate endDate;
    private String country;
    private Integer customerNumber;
}
