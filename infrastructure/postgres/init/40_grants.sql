-- The reader is reserved for Airbyte and has no source write privileges.
-- Apply the same grants in each database and include future generator-owned tables.
\connect ecommerce
REVOKE ALL ON DATABASE ecommerce FROM PUBLIC;
GRANT CONNECT ON DATABASE ecommerce TO commerce_reader;
GRANT USAGE ON SCHEMA public TO commerce_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO commerce_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE commerce_generator IN SCHEMA public
    GRANT SELECT ON TABLES TO commerce_reader;

\connect crm
REVOKE ALL ON DATABASE crm FROM PUBLIC;
GRANT CONNECT ON DATABASE crm TO commerce_reader;
GRANT USAGE ON SCHEMA public TO commerce_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO commerce_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE commerce_generator IN SCHEMA public
    GRANT SELECT ON TABLES TO commerce_reader;

\connect erp
REVOKE ALL ON DATABASE erp FROM PUBLIC;
GRANT CONNECT ON DATABASE erp TO commerce_reader;
GRANT USAGE ON SCHEMA public TO commerce_reader;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO commerce_reader;
ALTER DEFAULT PRIVILEGES FOR ROLE commerce_generator IN SCHEMA public
    GRANT SELECT ON TABLES TO commerce_reader;
