package sit.int261.m3.exceptions;

import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;
import org.springframework.web.server.ResponseStatusException;

import java.util.Map;

// ดักจับ Exception ที่เกิดใน Controller/Service เพื่อแปลงเป็น JSON (ไม่ดัก 401/403 ของ Security Filter)
@RestControllerAdvice
public class GlobalExceptionHandler {

    // จัดการ Error ที่โยนจาก Service/Controller ด้วย ResponseStatusException (เช่น 400, 403, 404)
    @ExceptionHandler(ResponseStatusException.class)
    public ResponseEntity<Map<String, Object>> handleResponseStatus(ResponseStatusException ex) {
        int statusCode = ex.getStatusCode().value();
        HttpStatus resolved = HttpStatus.resolve(statusCode);
        String error = resolved != null ? resolved.getReasonPhrase() : ex.getStatusCode().toString();
        String message = ex.getReason() != null ? ex.getReason() : error;

        return ResponseEntity.status(ex.getStatusCode()).body(Map.of(
                "status", statusCode,
                "error", error,
                "message", message
        ));
    }

    // จัดการกรณีส่ง Query Param ผิดชนิด (เช่น ส่งตัวอักษรในช่องตัวเลขหรือวันที่) -> คืน 400 Bad Request
    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    public ResponseEntity<Map<String, Object>> handleTypeMismatch(MethodArgumentTypeMismatchException ex) {
        return ResponseEntity.badRequest().body(Map.of(
                "status", HttpStatus.BAD_REQUEST.value(),
                "error", HttpStatus.BAD_REQUEST.getReasonPhrase(),
                "message", "Invalid parameter: " + ex.getName()
        ));
    }
}
