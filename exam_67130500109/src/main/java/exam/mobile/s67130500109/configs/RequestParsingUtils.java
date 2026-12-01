package exam.mobile.s67130500109.configs;

import exam.mobile.s67130500109.exceptions.InvalidRequestException;
import jakarta.servlet.http.HttpServletRequest;

import java.math.BigDecimal;
import java.util.Map;
import java.util.Set;

/**
 * Shared parsing and strict-type helpers for request parameters, path variables, and DTO setters.
 */
public final class RequestParsingUtils {
    private RequestParsingUtils() {
    }

    public static Long parsePositiveId(String raw, String fieldName) {
        if (raw == null || !raw.matches("[0-9]+")) {
            throw new InvalidRequestException(fieldName + " must be a positive integer");
        }
        try {
            long id = Long.parseLong(raw);
            if (id <= 0) {
                throw new InvalidRequestException(fieldName + " must be a positive integer");
            }
            return id;
        } catch (NumberFormatException ex) {
            throw new InvalidRequestException(fieldName + " is out of range");
        }
    }

    public static void validateAllowedQueryParams(HttpServletRequest request, Set<String> allowedParams) {
        Map<String, String[]> params = request.getParameterMap();
        for (Map.Entry<String, String[]> entry : params.entrySet()) {
            String key = entry.getKey();
            if (!allowedParams.contains(key)) {
                throw new InvalidRequestException("Unknown query parameter: " + key);
            }
            if (entry.getValue() == null || entry.getValue().length != 1) {
                throw new InvalidRequestException("Duplicate query parameter: " + key);
            }
        }
    }

    public static BigDecimal parseNonNegativeDecimal(String raw, String fieldName) {
        if (raw == null || raw.isBlank() || !raw.equals(raw.strip())) {
            throw new InvalidRequestException(fieldName + " must be a non-negative number");
        }
        try {
            BigDecimal value = new BigDecimal(raw);
            if (value.compareTo(BigDecimal.ZERO) < 0) {
                throw new InvalidRequestException(fieldName + " must be non-negative");
            }
            return value;
        } catch (NumberFormatException ex) {
            throw new InvalidRequestException(fieldName + " must be a valid number");
        }
    }

    public static String toTrimmedString(Object value, String field) {
        if (value == null) {
            return null;
        }
        if (!(value instanceof String s)) {
            throw new IllegalArgumentException(field + " must be a string");
        }
        return s.strip();
    }

    public static String toStringOrNull(Object value, String field) {
        if (value == null) {
            return null;
        }
        if (!(value instanceof String s)) {
            throw new IllegalArgumentException(field + " must be a string");
        }
        return s;
    }

    public static Long toStrictLong(Object value, String field) {
        if (value == null) {
            return null;
        }
        if (value instanceof Integer i) {
            return i.longValue();
        }
        if (value instanceof Long l) {
            return l;
        }
        throw new IllegalArgumentException(field + " must be an integer");
    }

    public static Integer toStrictInteger(Object value, String field) {
        if (value == null) {
            return null;
        }
        if (value instanceof Integer i) {
            return i;
        }
        if (value instanceof Long l && l >= Integer.MIN_VALUE && l <= Integer.MAX_VALUE) {
            return l.intValue();
        }
        throw new IllegalArgumentException(field + " must be an integer");
    }
}
