package exam.mobile.s67130500109.repositories;

import exam.mobile.s67130500109.entities.Product;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ProductRepository extends JpaRepository<Product, Long> {
}
