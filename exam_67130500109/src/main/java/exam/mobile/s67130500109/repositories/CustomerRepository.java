package exam.mobile.s67130500109.repositories;

import exam.mobile.s67130500109.entities.Customer;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;
import java.util.Optional;

public interface CustomerRepository extends JpaRepository<Customer, Long> {
    boolean existsByEmail(String email);

    boolean existsByEmailAndIdNot(String email, Long id);

    List<Customer> findAllByOrderByIdAsc();

    Optional<Customer> findById(Long id);
}
