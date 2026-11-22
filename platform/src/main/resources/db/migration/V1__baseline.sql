-- Baseline migration: records the schema lineage; no business tables yet.
create table schema_info (
    key   text primary key,
    value text not null
);
insert into schema_info (key, value) values ('baseline', 'c0-s3');
