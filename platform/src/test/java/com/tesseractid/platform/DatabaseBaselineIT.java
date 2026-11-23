package com.tesseractid.platform;

import static org.assertj.core.api.Assertions.assertThat;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.testcontainers.service.connection.ServiceConnection;
import org.springframework.jdbc.core.JdbcTemplate;
import org.testcontainers.junit.jupiter.Container;
import org.testcontainers.junit.jupiter.Testcontainers;
import org.testcontainers.postgresql.PostgreSQLContainer;

@SpringBootTest(classes = TesseractPlatformApplication.class)
@Testcontainers
class DatabaseBaselineIT {

  @Container @ServiceConnection
  static PostgreSQLContainer postgres = new PostgreSQLContainer("postgres:17-alpine");

  @Autowired JdbcTemplate jdbc;

  @Test
  void flywayAppliedAtLeastOneSuccessfulMigration() {
    Integer applied =
        jdbc.queryForObject(
            "select count(*) from flyway_schema_history where success = true", Integer.class);
    assertThat(applied).isNotNull().isGreaterThanOrEqualTo(1);
  }

  @Test
  void noFailedMigrations() {
    Integer failed =
        jdbc.queryForObject(
            "select count(*) from flyway_schema_history where success = false", Integer.class);
    assertThat(failed).isZero();
  }
}
