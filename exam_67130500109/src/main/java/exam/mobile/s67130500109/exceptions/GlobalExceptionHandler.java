package exam.mobile.s67130500109.exceptions;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.dao.DataIntegrityViolationException;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.validation.FieldError;
import org.springframework.web.HttpMediaTypeNotAcceptableException;
import org.springframework.web.HttpMediaTypeNotSupportedException;
import org.springframework.web.HttpRequestMethodNotSupportedException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingServletRequestParameterException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.HandlerMethodValidationException;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.servlet.resource.NoResourceFoundException;

import java.io.IOException;

@RestControllerAdvice
public class GlobalExceptionHandler {

    private ResponseEntity<ErrorResponse> createErrorResponse(
            HttpStatus status, String code, String message, HttpServletRequest req) {
        return ResponseEntity.status(status)
                .contentType(MediaType.APPLICATION_JSON)
                .body(new ErrorResponse(status.value(), code, message, req.getRequestURI()));
    }

    // ---- business ----
    @ExceptionHandler(CustomerNotFoundException.class)
    public ResponseEntity<ErrorResponse> customerNotFound(CustomerNotFoundException ex, HttpServletRequest req) {
        return createErrorResponse(HttpStatus.NOT_FOUND, "CUSTOMER_NOT_FOUND", ex.getMessage(), req);
    }

    @ExceptionHandler(OrderNotFoundException.class)
    public ResponseEntity<ErrorResponse> orderNotFound(OrderNotFoundException ex, HttpServletRequest req) {
        return createErrorResponse(HttpStatus.NOT_FOUND, "ORDER_NOT_FOUND", ex.getMessage(), req);
    }

    @ExceptionHandler(ProductNotFoundException.class)
    public ResponseEntity<ErrorResponse> productNotFound(ProductNotFoundException ex, HttpServletRequest req) {
        return createErrorResponse(HttpStatus.NOT_FOUND, "PRODUCT_NOT_FOUND", ex.getMessage(), req);
    }

    @ExceptionHandler(DuplicateEmailException.class)
    public ResponseEntity<ErrorResponse> duplicateEmail(DuplicateEmailException ex, HttpServletRequest req) {
        return createErrorResponse(HttpStatus.CONFLICT, "DUPLICATE_EMAIL", ex.getMessage(), req);
    }

    @ExceptionHandler(CustomerHasOrdersException.class)
    public ResponseEntity<ErrorResponse> customerHasOrders(CustomerHasOrdersException ex, HttpServletRequest req) {
        return createErrorResponse(HttpStatus.CONFLICT, "CUSTOMER_HAS_ORDERS", ex.getMessage(), req);
    }

    @ExceptionHandler(ProductInactiveException.class)
    public ResponseEntity<ErrorResponse> productInactive(ProductInactiveException ex, HttpServletRequest req) {
        return createErrorResponse(HttpStatus.CONFLICT, "PRODUCT_INACTIVE", ex.getMessage(), req);
    }

    @ExceptionHandler(DataIntegrityViolationException.class)
    public ResponseEntity<ErrorResponse> dataIntegrity(DataIntegrityViolationException ex, HttpServletRequest req) {
        return createErrorResponse(HttpStatus.CONFLICT, "CONFLICT", "Data integrity conflict", req);
    }

    // ---- validate ----
    @ExceptionHandler(MethodArgumentNotValidException.class)
    public ResponseEntity<ErrorResponse> validation(MethodArgumentNotValidException ex, HttpServletRequest req) {
        ErrorResponse body = new ErrorResponse(400, "VALIDATION_ERROR",
                "Validation failed", req.getRequestURI());
        for (FieldError fe : ex.getBindingResult().getFieldErrors()) {
            body.addValidationError(fe.getField(), fe.getDefaultMessage());
        }
        return ResponseEntity.badRequest().contentType(MediaType.APPLICATION_JSON).body(body);
    }

    // ---- request errors ----
    @ExceptionHandler({HttpMessageNotReadableException.class,
            MethodArgumentTypeMismatchException.class,
            MissingServletRequestParameterException.class,
            InvalidRequestException.class})
    public ResponseEntity<ErrorResponse> invalidRequest(Exception ex, HttpServletRequest req) {
        String message = ex instanceof InvalidRequestException ? ex.getMessage() : "Invalid request";
        return createErrorResponse(HttpStatus.BAD_REQUEST, "INVALID_REQUEST", message, req);
    }

    @ExceptionHandler(HandlerMethodValidationException.class)
    public ResponseEntity<ErrorResponse> methodValidation(HandlerMethodValidationException ex, HttpServletRequest req) {
        ErrorResponse body = new ErrorResponse(400, "VALIDATION_ERROR",
                "Validation failed", req.getRequestURI());

        for (var result : ex.getParameterValidationResults()) {
            if (result instanceof org.springframework.validation.method.ParameterErrors errors) {
                for (FieldError fe : errors.getFieldErrors()) {
                    body.addValidationError(fe.getField(), fe.getDefaultMessage());
                }
            }
        }

        if (body.getFieldErrors().isEmpty()) {
            return createErrorResponse(HttpStatus.BAD_REQUEST, "INVALID_REQUEST", "Invalid request", req);
        }
        return ResponseEntity.badRequest().contentType(MediaType.APPLICATION_JSON).body(body);
    }

    @ExceptionHandler(HttpMediaTypeNotSupportedException.class)
    public ResponseEntity<ErrorResponse> mediaType(HttpServletRequest req) {
        return createErrorResponse(HttpStatus.UNSUPPORTED_MEDIA_TYPE, "UNSUPPORTED_MEDIA_TYPE",
                "Unsupported media type", req);
    }

    @ExceptionHandler(HttpRequestMethodNotSupportedException.class)
    public ResponseEntity<ErrorResponse> methodNotAllowed(HttpServletRequest req) {
        return createErrorResponse(HttpStatus.METHOD_NOT_ALLOWED, "METHOD_NOT_ALLOWED",
                "Method not allowed", req);
    }

    @ExceptionHandler(HttpMediaTypeNotAcceptableException.class)
    public void notAcceptable(HttpServletRequest req, HttpServletResponse res) throws IOException {
        res.setStatus(406);
        res.setContentType("application/json");
        String safePath = req.getRequestURI().replace("\\", "\\\\").replace("\"", "\\\"");
        res.getWriter().write("{\"status\":406,\"code\":\"NOT_ACCEPTABLE\",\"message\":\"Not acceptable\","
                + "\"path\":\"" + safePath + "\",\"fieldErrors\":[]}");
    }

    @ExceptionHandler(NoResourceFoundException.class)
    public ResponseEntity<ErrorResponse> noResourceFound(NoResourceFoundException ex, HttpServletRequest req) {
        return createErrorResponse(HttpStatus.NOT_FOUND, "NOT_FOUND", "Resource not found", req);
    }

    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> unexpected(Exception ex, HttpServletRequest req) {
        return createErrorResponse(HttpStatus.INTERNAL_SERVER_ERROR, "INTERNAL_ERROR",
                "Unexpected error", req);
    }
}
