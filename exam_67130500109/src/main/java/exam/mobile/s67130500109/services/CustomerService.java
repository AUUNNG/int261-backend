package exam.mobile.s67130500109.services;

import exam.mobile.s67130500109.dtos.CustomerRequest;
import exam.mobile.s67130500109.dtos.CustomerResponse;
import exam.mobile.s67130500109.entities.Customer;
import exam.mobile.s67130500109.exceptions.CustomerHasOrdersException;
import exam.mobile.s67130500109.exceptions.CustomerNotFoundException;
import exam.mobile.s67130500109.exceptions.DuplicateEmailException;
import exam.mobile.s67130500109.repositories.CustomerRepository;
import exam.mobile.s67130500109.repositories.ShopOrderRepository;
import org.modelmapper.ModelMapper;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
public class CustomerService {
    private final CustomerRepository customerRepository;
    private final ShopOrderRepository shopOrderRepository;
    private final ModelMapper modelMapper;

    public CustomerService(CustomerRepository customerRepository, ShopOrderRepository shopOrderRepository) {
        this.customerRepository = customerRepository;
        this.shopOrderRepository = shopOrderRepository;
        this.modelMapper = new ModelMapper();
    }

    @Transactional(readOnly = true)
    public List<CustomerResponse> getCustomers() {
        return customerRepository.findAllByOrderByIdAsc().stream()
                .map(customer -> modelMapper.map(customer, CustomerResponse.class))
                .toList();
    }

    @Transactional(readOnly = true)
    public CustomerResponse getCustomer(Long id) {
        Customer customer = findCustomerOrThrow(id);
        return modelMapper.map(customer, CustomerResponse.class);
    }

    @Transactional
    public CustomerResponse createCustomer(CustomerRequest customerRequest) {
        if (customerRepository.existsByEmail(customerRequest.getEmail())) {
            throw new DuplicateEmailException("Email already exists: " + customerRequest.getEmail());
        }
        Customer customer = new Customer();
        applyRequest(customer, customerRequest);
        Customer saved = customerRepository.save(customer);
        return modelMapper.map(saved, CustomerResponse.class);
    }

    @Transactional
    public CustomerResponse updateCustomer(Long id, CustomerRequest customerRequest) {
        Customer customer = findCustomerOrThrow(id);
        if (customerRepository.existsByEmailAndIdNot(customerRequest.getEmail(), id)) {
            throw new DuplicateEmailException("Email already exists: " + customerRequest.getEmail());
        }
        applyRequest(customer, customerRequest);
        Customer saved = customerRepository.save(customer);
        return modelMapper.map(saved, CustomerResponse.class);
    }

    @Transactional
    public void deleteCustomer(Long id) {
        if (!customerRepository.existsById(id)) {
            throw new CustomerNotFoundException("Customer not found for id " + id);
        }
        if (shopOrderRepository.existsByCustomerId(id)) {
            throw new CustomerHasOrdersException("Cannot delete customer with existing orders for id " + id);
        }
        customerRepository.deleteById(id);
    }

    private Customer findCustomerOrThrow(Long id) {
        return customerRepository.findById(id)
                .orElseThrow(() -> new CustomerNotFoundException("Customer not found for id " + id));
    }

    private void applyRequest(Customer customer, CustomerRequest request) {
        customer.setName(request.getName());
        customer.setEmail(request.getEmail());
        customer.setPhone(request.getPhone());
        customer.setAddress(request.getAddress());
    }
}
