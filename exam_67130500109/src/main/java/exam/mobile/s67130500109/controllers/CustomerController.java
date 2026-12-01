package exam.mobile.s67130500109.controllers;

import exam.mobile.s67130500109.configs.RequestParsingUtils;
import exam.mobile.s67130500109.dtos.CustomerRequest;
import exam.mobile.s67130500109.dtos.CustomerResponse;
import exam.mobile.s67130500109.services.CustomerService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.support.ServletUriComponentsBuilder;

import java.net.URI;
import java.util.List;
import java.util.Set;

@RestController
@RequestMapping("/api/v1/${exam.student-id}/customers")
public class CustomerController {
    private final CustomerService customerService;

    public CustomerController(CustomerService customerService) {
        this.customerService = customerService;
    }

    @GetMapping
    public ResponseEntity<List<CustomerResponse>> getCustomers(HttpServletRequest request) {
        RequestParsingUtils.validateAllowedQueryParams(request, Set.of());
        return ResponseEntity.ok(customerService.getCustomers());
    }

    @GetMapping("/{id}")
    public ResponseEntity<CustomerResponse> getCustomer(@PathVariable String id, HttpServletRequest request) {
        RequestParsingUtils.validateAllowedQueryParams(request, Set.of());
        Long customerId = RequestParsingUtils.parsePositiveId(id, "customer id");
        return ResponseEntity.ok(customerService.getCustomer(customerId));
    }

    @PostMapping
    public ResponseEntity<CustomerResponse> createCustomer(@Valid @RequestBody CustomerRequest customerRequest) {
        CustomerResponse created = customerService.createCustomer(customerRequest);
        URI location = ServletUriComponentsBuilder.fromCurrentRequestUri()
                .path("/{id}")
                .buildAndExpand(created.getId())
                .toUri();
        return ResponseEntity.created(location).body(created);
    }

    @PutMapping("/{id}")
    public ResponseEntity<CustomerResponse> updateCustomer(
            @PathVariable String id,
            @Valid @RequestBody CustomerRequest customerRequest) {
        Long customerId = RequestParsingUtils.parsePositiveId(id, "customer id");
        return ResponseEntity.ok(customerService.updateCustomer(customerId, customerRequest));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> deleteCustomer(@PathVariable String id) {
        Long customerId = RequestParsingUtils.parsePositiveId(id, "customer id");
        customerService.deleteCustomer(customerId);
        return ResponseEntity.noContent().build();
    }
}
