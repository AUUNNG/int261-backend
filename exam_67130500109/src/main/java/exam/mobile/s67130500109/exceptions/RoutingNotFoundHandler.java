package exam.mobile.s67130500109.exceptions;

import org.springframework.web.bind.annotation.*;
import org.springframework.web.servlet.resource.NoResourceFoundException;
import org.springframework.core.annotation.Order;
import org.springframework.core.Ordered;
import org.springframework.http.ResponseEntity;

// Supplied infrastructure: wrong student prefix is a route error, not a business DTO error.
@RestControllerAdvice
@Order(Ordered.HIGHEST_PRECEDENCE)
public class RoutingNotFoundHandler {
    @ExceptionHandler(NoResourceFoundException.class)
    public ResponseEntity<Void> noRoute(NoResourceFoundException e) {
        return ResponseEntity.notFound().build();
    }
}
