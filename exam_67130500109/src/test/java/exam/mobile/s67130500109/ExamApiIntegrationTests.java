package exam.mobile.s67130500109;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.MvcResult;
import org.springframework.transaction.annotation.Transactional;

import static org.hamcrest.Matchers.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.*;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.*;

@SpringBootTest
@AutoConfigureMockMvc
@Transactional
class ExamApiIntegrationTests {
    private static final String PREFIX = "/api/v1/67130500109";

    @Autowired
    private MockMvc mockMvc;

    @Test
    void productsCatalogReturnsSeededProducts() throws Exception {
        mockMvc.perform(get(PREFIX + "/products"))
                .andExpect(status().isOk())
                .andExpect(content().contentTypeCompatibleWith(MediaType.APPLICATION_JSON))
                .andExpect(jsonPath("$", hasSize(12)))
                .andExpect(jsonPath("$[0].id", is(1)))
                .andExpect(jsonPath("$[0].sku", is("PHONE-001")));
    }

    @Test
    void customerCrudAndValidation() throws Exception {
        mockMvc.perform(get(PREFIX + "/customers"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$", hasSize(30)))
                .andExpect(jsonPath("$[0].id", is(1)))
                .andExpect(jsonPath("$[29].id", is(30)));

        mockMvc.perform(get(PREFIX + "/customers/999999"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.code", is("CUSTOMER_NOT_FOUND")))
                .andExpect(jsonPath("$.fieldErrors", hasSize(0)));

        mockMvc.perform(get(PREFIX + "/customers/0"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code", is("INVALID_REQUEST")));

        mockMvc.perform(get(PREFIX + "/customers/-1"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code", is("INVALID_REQUEST")));

        // Validation error (including null email without throwing NPE)
        mockMvc.perform(post(PREFIX + "/customers")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"\",\"phone\":\"x\"}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code", is("VALIDATION_ERROR")))
                .andExpect(jsonPath("$.fieldErrors", not(empty())));

        // Strict type rejection
        mockMvc.perform(post(PREFIX + "/customers")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":123,\"email\":\"a@b.com\",\"phone\":\"0812345678\"}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code", is("INVALID_REQUEST")));

        // Duplicate email (case-insensitive after normalization)
        mockMvc.perform(post(PREFIX + "/customers")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"Dup\",\"email\":\"  CUSTOMER01@EXAMPLE.TEST \",\"phone\":\"0812345678\"}"))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.code", is("DUPLICATE_EMAIL")));

        // Create valid customer -> 201 + Location
        MvcResult created = mockMvc.perform(post(PREFIX + "/customers")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"  New Buyer \",\"email\":\"NEWBUYER@EXAMPLE.TEST\",\"phone\":\"0812345678\",\"address\":null}"))
                .andExpect(status().isCreated())
                .andExpect(header().string("Location", endsWith(PREFIX + "/customers/31")))
                .andExpect(jsonPath("$.id", is(31)))
                .andExpect(jsonPath("$.name", is("New Buyer")))
                .andExpect(jsonPath("$.email", is("newbuyer@example.test")))
                .andReturn();

        String location = created.getResponse().getHeader("Location");
        mockMvc.perform(get(location))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id", is(31)));

        // Update customer 25
        mockMvc.perform(put(PREFIX + "/customers/25")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"name\":\"Updated 25\",\"email\":\"updated25@example.test\",\"phone\":\"0899999999\",\"address\":null}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id", is(25)))
                .andExpect(jsonPath("$.name", is("Updated 25")))
                .andExpect(jsonPath("$.address").value(nullValue()));

        // Delete customer with existing orders -> 409
        mockMvc.perform(delete(PREFIX + "/customers/1"))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.code", is("CUSTOMER_HAS_ORDERS")));

        // Delete customer without orders -> 204
        mockMvc.perform(delete(PREFIX + "/customers/26"))
                .andExpect(status().isNoContent())
                .andExpect(content().string(""));

        mockMvc.perform(get(PREFIX + "/customers/26"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.code", is("CUSTOMER_NOT_FOUND")));
    }

    @Test
    void orderCrudFilteringAndBusinessRules() throws Exception {
        mockMvc.perform(get(PREFIX + "/orders/1"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id", is(1)))
                .andExpect(jsonPath("$.customer.id", is(1)))
                .andExpect(jsonPath("$.items", hasSize(2)))
                .andExpect(jsonPath("$.total", is(55960.5)));

        mockMvc.perform(get(PREFIX + "/orders/999999"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.code", is("ORDER_NOT_FOUND")));

        // Filtering with AND
        mockMvc.perform(get(PREFIX + "/orders?customerId=1&minTotal=50000"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$", hasSize(1)))
                .andExpect(jsonPath("$[0].id", is(1)));

        // Invalid filter
        mockMvc.perform(get(PREFIX + "/orders?minTotal=-1"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code", is("INVALID_REQUEST")))
                .andExpect(jsonPath("$.path", is(PREFIX + "/orders")));

        mockMvc.perform(get(PREFIX + "/orders?unknown=1"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code", is("INVALID_REQUEST")));

        // Create order -> 201 + Location + calculated total
        mockMvc.perform(post(PREFIX + "/orders")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"customerId\":1,\"items\":[{\"productId\":1,\"quantity\":2},{\"productId\":8,\"quantity\":3}]}"))
                .andExpect(status().isCreated())
                .andExpect(header().string("Location", endsWith(PREFIX + "/orders/7")))
                .andExpect(jsonPath("$.id", is(7)))
                .andExpect(jsonPath("$.customer.id", is(1)))
                .andExpect(jsonPath("$.items", hasSize(2)))
                .andExpect(jsonPath("$.total", is(39980.3)));

        // Inactive product -> 409 PRODUCT_INACTIVE
        mockMvc.perform(post(PREFIX + "/orders")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"customerId\":1,\"items\":[{\"productId\":11,\"quantity\":1}]}"))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.code", is("PRODUCT_INACTIVE")));

        // Duplicate product in order -> 400 INVALID_REQUEST
        mockMvc.perform(post(PREFIX + "/orders")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"customerId\":1,\"items\":[{\"productId\":1,\"quantity\":1},{\"productId\":1,\"quantity\":2}]}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code", is("INVALID_REQUEST")));

        // Validation error (quantity > 20)
        mockMvc.perform(post(PREFIX + "/orders")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"customerId\":1,\"items\":[{\"productId\":1,\"quantity\":21}]}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code", is("VALIDATION_ERROR")));

        // Float for int -> 400 INVALID_REQUEST
        mockMvc.perform(post(PREFIX + "/orders")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"customerId\":1,\"items\":[{\"productId\":1,\"quantity\":1.5}]}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.code", is("INVALID_REQUEST")));

        // Update order 1 (including reusing productId=1)
        mockMvc.perform(put(PREFIX + "/orders/1")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{\"customerId\":2,\"items\":[{\"productId\":1,\"quantity\":1}]}"))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.id", is(1)))
                .andExpect(jsonPath("$.customer.id", is(2)))
                .andExpect(jsonPath("$.items", hasSize(1)))
                .andExpect(jsonPath("$.total", is(19990.0)));

        // Delete order 6
        mockMvc.perform(delete(PREFIX + "/orders/6"))
                .andExpect(status().isNoContent())
                .andExpect(content().string(""));

        mockMvc.perform(get(PREFIX + "/orders/6"))
                .andExpect(status().isNotFound())
                .andExpect(jsonPath("$.code", is("ORDER_NOT_FOUND")));
    }

    @Test
    void routingAndMethodNotAllowed() throws Exception {
        mockMvc.perform(get("/api/v1/00000000000/customers"))
                .andExpect(status().isNotFound())
                .andExpect(content().string(""));

        mockMvc.perform(post(PREFIX + "/products")
                        .contentType(MediaType.APPLICATION_JSON)
                        .content("{}"))
                .andExpect(status().isMethodNotAllowed())
                .andExpect(jsonPath("$.code", is("METHOD_NOT_ALLOWED")));
    }
}
